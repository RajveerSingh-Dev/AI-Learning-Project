def correlate(apk,events):
 iocs={x['value'].lower() for x in apk.get('iocs',[]) if x['type'] in ('domain','ip','url')}; pkg=apk.get('package_name','').lower(); installs=[e for e in events if e['source']=='apk_install' and (not e.get('actor_pkg') or pkg in e.get('actor_pkg','').lower())]; chains=[]
 for ins in installs:
  from datetime import datetime
  try: t=datetime.fromisoformat(ins['timestamp_utc'].replace('Z','+00:00'))
  except: continue
  hits=[]
  for e in events:
   try: delta=(datetime.fromisoformat(e['timestamp_utc'].replace('Z','+00:00'))-t).total_seconds()
   except: continue
   target=(e.get('target') or '').lower()
   if 0<=delta<=600 and e['source'] in ('network_dns','network_http') and any(ioc in target for ioc in iocs): e['is_correlated']=True; e['severity']='critical'; hits.append(e)
  if hits: chains.append({'title':'Install → embedded IOC contact','confidence':0.94,'start_utc':ins['timestamp_utc'],'end_utc':hits[-1]['timestamp_utc'],'event_ids':[ins['id']]+[e['id'] for e in hits],'explanation':'Observed network event matched an APK-embedded IOC within 10 minutes of installation.'})
 nodes=[{'id':'apk','label':apk.get('package_name','APK'),'type':'APK'}]; edges=[]
 cert=apk.get('certificate',{}); nodes.append({'id':'cert','label':cert.get('sha256_fingerprint') or 'Signer unavailable','type':'Cert'}); edges.append({'source':'apk','target':'cert','label':'SIGNED_BY'})
 for idx,x in enumerate(apk.get('iocs',[])):
  if x['type'] not in ('domain','ip','url'): continue
  ident='ioc'+str(idx); nodes.append({'id':ident,'label':x['value'],'type':x['type'].upper()}); edges.append({'source':'apk','target':ident,'label':'CONTAINS_IOC'})
  if any(x['value'].lower() in (e.get('target') or '').lower() for e in events): edges.append({'source':ident,'target':'event','label':'CONTACTED_AT'})
 if any(e.get('is_correlated') for e in events): nodes.append({'id':'event','label':'Observed C2 contact','type':'EVENT'})
 for p in apk.get('high_risk_permissions',[]):
  ident='perm'+str(len(nodes)); nodes.append({'id':ident,'label':p.split('.')[-1],'type':'Permission'}); edges.append({'source':'apk','target':ident,'label':'REQUESTS'})
 return {'chains':chains,'graph':{'nodes':nodes,'edges':edges}}
