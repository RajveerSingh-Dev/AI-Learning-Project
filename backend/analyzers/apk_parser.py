"""Static APK triage. Uses Androguard when installed; ZIP/string fallback stays non-executing."""
import hashlib, io, re, zipfile
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from .risk_scorer import score

SUSPICIOUS={'READ_SMS':'communications','RECEIVE_SMS':'communications','READ_CALL_LOG':'communications','RECORD_AUDIO':'surveillance','ACCESS_FINE_LOCATION':'location','ACCESS_COARSE_LOCATION':'location','BIND_ACCESSIBILITY_SERVICE':'accessibility','SYSTEM_ALERT_WINDOW':'overlay','REQUEST_INSTALL_PACKAGES':'sideloading','READ_CONTACTS':'contacts'}
URL=re.compile(r'https?://[^\s\"\'<>]+',re.I)
IP=re.compile(r'(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])')
DOMAIN=re.compile(r'(?i)(?<![@\w.-])(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}(?![\w.-])')
SUSPICIOUS_APIS=['DexClassLoader','PathClassLoader','Runtime.exec','SmsManager','MediaRecorder']

def _cert_details(cert):
    try:
        raw=cert.public_bytes(serialization.Encoding.DER) if isinstance(cert,x509.Certificate) else cert.dump()
        parsed=x509.load_der_x509_certificate(raw)
        subject=parsed.subject.rfc4514_string(); issuer=parsed.issuer.rfc4514_string()
        return {'subject':subject,'issuer':issuer,'serial_number':format(parsed.serial_number,'X'),'valid_from':parsed.not_valid_before_utc.isoformat(),'valid_to':parsed.not_valid_after_utc.isoformat(),'sha256_fingerprint':parsed.fingerprint(hashes.SHA256()).hex(':').upper(),'self_signed':parsed.subject==parsed.issuer}
    except Exception as e:
        return {'subject':'Certificate present; details unavailable','issuer':'Unavailable','serial_number':None,'valid_from':None,'valid_to':None,'sha256_fingerprint':None,'self_signed':False,'parse_warning':str(e)[:120]}

def _strings(raw):
    # Readable strings from each ZIP member (DEX/resource strings often survive UTF-8 decoding).
    found=[]
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            for info in z.infolist():
                if info.file_size>50*1024*1024: continue
                if info.filename.endswith(('.xml','.dex','.arsc','.txt','.json','.properties','.html','.js')):
                    found.append((info.filename,z.read(info.filename).decode('utf-8','ignore')))
    except Exception: pass
    return found

def _fallback_manifest(text, meta):
    m=re.search(r'package="([^"]+)"',text); meta['package_name']=m.group(1) if m else meta['package_name']
    m=re.search(r'android:versionName="([^"]+)"',text); meta['version_name']=m.group(1) if m else meta['version_name']
    for attr,key in [('minSdkVersion','min_sdk'),('targetSdkVersion','target_sdk')]:
        m=re.search(r'android:'+attr+r'="(\d+)"',text); meta[key]=int(m.group(1)) if m else meta[key]
    meta['permissions']=sorted(set(re.findall(r'(?:android\.permission\.|uses-permission[^>]*name=")([A-Z0-9_\.]+)',text)))
    for typ,name,chunk in re.findall(r'<(activity|service|receiver|provider)\b([^>]*)>',text):
        nm=re.search(r'android:name="([^"]+)"',name)
        if nm: meta['components'].append({'type':typ,'name':nm.group(1),'exported':'android:exported="true"' in name})
    meta['boot_receiver']='BOOT_COMPLETED' in text

def _androguard(raw, meta):
    """Best-effort compiled manifest, cert and DEX analysis. Returns whether it ran."""
    try:
        from androguard.misc import AnalyzeAPK
        apk_obj,dex_list,dx=AnalyzeAPK(raw)
        meta['package_name']=apk_obj.get_package() or meta['package_name']
        meta['version_name']=apk_obj.get_androidversion_name() or meta['version_name']
        for meth,key in [('get_min_sdk_version','min_sdk'),('get_target_sdk_version','target_sdk')]:
            try:
                value=getattr(apk_obj,meth)(); meta[key]=int(value) if value is not None else None
            except Exception: pass
        meta['permissions']=sorted(set(apk_obj.get_permissions() or []))
        meta['components']=[]
        for kind, getter in [('activity','get_activities'),('service','get_services'),('receiver','get_receivers'),('provider','get_providers')]:
            try:
                for name in getattr(apk_obj,getter)() or []:
                    meta['components'].append({'type':kind,'name':str(name),'exported':None})
            except Exception: pass
        try: meta['boot_receiver']='BOOT_COMPLETED' in str(apk_obj.get_android_manifest_xml())
        except Exception: pass
        certs=[]
        try: certs=list(apk_obj.get_certificates() or [])
        except Exception: pass
        if certs: meta['certificate']=_cert_details(certs[0])
        inventory=[]; invocation=[]; method_evidence=[]; strings=[]
        try:
            for m in dx.get_methods():
                method=m.get_method(); cls=str(method.get_class_name()); name=str(method.get_name()); signature=str(method.get_descriptor())
                info={'class_name':cls,'method_name':name,'descriptor':signature}; inventory.append(info)
                chunks=[]
                try:
                    code=method.get_code()
                    if code:
                        for ins in code.get_bc().get_instructions(): chunks.append(str(ins.get_name())+' '+str(ins.get_output()))
                except Exception: pass
                body=' '.join(chunks)
                refs=[]
                try:
                    for _,target,_off in m.get_xref_to(): refs.append({'class_name':str(target.get_method().get_class_name()),'method_name':str(target.get_method().get_name())})
                except Exception: pass
                if refs: invocation.append({'caller':cls+'->'+name,'calls':refs[:100]})
                strings += re.findall(r'(?:(?:const-string|const-string/jumbo)\s+[^,]+,\s*)["\']([^"\']+)',body)
                terms=['android_id','Settings$Secure;->getString','Build;->SERIAL','getDeviceId','getImei','getLastKnownLocation','requestLocationUpdates','FusedLocationProviderClient','getLatitude','getLongitude','DexClassLoader','PathClassLoader','SmsManager','MediaRecorder','Runtime;->exec']
                hits=[term for term in terms if term.lower() in body.lower()]
                if hits: method_evidence.append({'class_name':cls,'method_name':name,'descriptor':signature,'indicators':hits,'invocations':refs[:30]})
        except Exception as e: meta['dex_warning']=str(e)[:180]
        meta['dex_inventory']={'dex_files':len(dex_list or []),'method_count':len(inventory),'class_count':len(set(x['class_name'] for x in inventory)),'methods':inventory[:300]}
        meta['method_invocations']=invocation[:500]; meta['method_evidence']=method_evidence[:300]
        meta['androguard_used']=True
        if strings: meta['_androguard_strings']=strings
        return True
    except ImportError:
        meta['androguard_used']=False; meta['analysis_notice']='Androguard not installed; using readable ZIP/string fallback.'; return False
    except Exception as e:
        meta['androguard_used']=False; meta['androguard_warning']=f'Androguard could not fully parse this APK: {str(e)[:180]}'; return False

def analyze_apk(raw, filename):
    sha=hashlib.sha256(raw).hexdigest()
    meta={'package_name':'unknown.package','version_name':None,'min_sdk':None,'target_sdk':None,'permissions':[],'components':[],'certificate':{'subject':'Unavailable','issuer':'Unavailable','serial_number':None,'valid_from':None,'valid_to':None,'sha256_fingerprint':None,'self_signed':False},'api_calls':[],'iocs':[],'boot_receiver':False,'dex_inventory':{'dex_files':0,'class_count':0,'method_count':0,'methods':[]},'method_invocations':[],'method_evidence':[],'behavior_indicators':[],'androguard_used':False}
    members=_strings(raw); joined='\n'.join(text for _,text in members)
    manifest='\n'.join(text for name,text in members if name.endswith('AndroidManifest.xml'))
    if manifest: _fallback_manifest(manifest,meta)
    parsed=_androguard(raw,meta)
    if not parsed and not zipfile.is_zipfile(io.BytesIO(raw)):
        meta['parse_warning']='Input is not a readable APK/ZIP archive.'
    elif not parsed and not manifest:
        meta['parse_warning']='Binary Android manifest requires Androguard; readable fallback could not decode it.'
    # Combine DEX code evidence and readable strings, keeping raw source location labels.
    all_text=joined+'\n'+'\n'.join(meta.pop('_androguard_strings',[]))
    for n in SUSPICIOUS_APIS:
        if n.lower() in all_text.lower(): meta['api_calls'].append(n)
    for ev in meta.get('method_evidence',[]):
        for hit in ev.get('indicators',[]):
            if hit in ('DexClassLoader','PathClassLoader','SmsManager','MediaRecorder'): meta['api_calls'].append(hit)
            if hit=='Runtime;->exec': meta['api_calls'].append('Runtime.exec')
    meta['api_calls']=sorted(set(meta['api_calls']))
    vals=set(URL.findall(all_text))|set(IP.findall(all_text))|set(DOMAIN.findall(all_text))
    for value in sorted(vals):
        value=value.rstrip('.,);]')
        if value.lower()==str(meta.get('package_name','')).lower(): continue
        typ='url' if value.lower().startswith(('http://','https://')) else ('ip' if IP.fullmatch(value) else 'domain')
        if typ=='domain' and value.lower().endswith(('.xml','.dex','.class')): continue
        meta['iocs'].append({'type':typ,'value':value,'severity':'high' if typ=='ip' or value.lower().startswith('http://') else 'medium','category':'embedded endpoint','source_location':'DEX/resources/readable strings'})
    for p in meta['permissions']:
        short=p.split('.')[-1]
        if short in SUSPICIOUS: meta['iocs'].append({'type':'permission','value':short,'severity':'high','category':SUSPICIOUS[short],'source_location':'AndroidManifest.xml'})
    # Explicit, auditable behavior indicators; declared permissions and code references remain separate evidence.
    perm_names={x.split('.')[-1] for x in meta['permissions']}; method_text=' '.join(str(x) for x in meta.get('method_evidence',[])).lower(); all_lower=all_text.lower()
    bd001_terms=['android_id','settings$secure;->getstring','build;->serial','getdeviceid','getimei']
    bd001_hits=[x for x in bd001_terms if x in (method_text+' '+all_lower)]
    if bd001_hits: meta['behavior_indicators'].append({'id':'BD-001','title':'Potential device identifier access','severity':'medium','evidence':bd001_hits,'locations':meta.get('method_evidence',[])[:30],'interpretation':'Static indicator only; does not confirm runtime access.'})
    loc_apis=['getlastknownlocation','requestlocationupdates','fusedlocationproviderclient','getlatitude','getlongitude']
    loc_hits=[x for x in loc_apis if x in (method_text+' '+all_lower)]; loc_perms=sorted(perm_names & {'ACCESS_FINE_LOCATION','ACCESS_COARSE_LOCATION'})
    if loc_hits or loc_perms: meta['behavior_indicators'].append({'id':'BD-002','title':'Potential location access','severity':'high' if loc_hits and loc_perms else 'medium','evidence':loc_hits,'permissions':loc_perms,'status':'API_AND_PERMISSION' if loc_hits and loc_perms else 'API_ONLY' if loc_hits else 'PERMISSION_ONLY','locations':meta.get('method_evidence',[])[:30],'interpretation':'Static indicators only; permission/API presence does not confirm runtime location access.'})
    meta.update(filename=filename,sha256=sha,package_name=meta['package_name'] or 'unknown.package')
    meta['high_risk_permissions']=[p for p in meta['permissions'] if p.split('.')[-1] in SUSPICIOUS]
    meta['behavior_indicators']=meta.get('behavior_indicators',[])
    risk,hits=score(meta); meta['risk_score']=risk; meta['risk_hits']=hits
    return meta
