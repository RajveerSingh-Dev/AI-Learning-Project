"""Timeline import with UTC normalization, provenance, duplicates, and unsequenced review bucket."""
import csv,hashlib,json,re,uuid
from datetime import timezone
from dateutil import parser as dt
SOURCES={'install':'apk_install','permission':'permission_grant','dns':'network_dns','http':'network_http','sms':'sms_event','process':'process_start','file':'file_mod'}
def _rows(text,filename):
    if filename.lower().endswith('.json'):
        val=json.loads(text); return val if isinstance(val,list) else val.get('events',[])
    if filename.lower().endswith('.csv'): return list(csv.DictReader(text.splitlines()))
    rows=[]
    for line in text.splitlines():
        m=re.search(r'(\d{4}-\d\d-\d\d[T ][^ ]+)',line)
        rows.append({'timestamp':m.group(1) if m else None,'message':line})
    return rows

def parse_logs(raw, filename='evidence.txt'):
    text=raw.decode('utf-8','replace') if isinstance(raw,bytes) else str(raw)
    try: rows=_rows(text,filename)
    except Exception as e: return {'events':[],'unsequenced':[],'duplicate_groups':[],'warning':f'Malformed input: {str(e)[:180]}'}
    out=[]; unseq=[]; duplicates={};
    for idx, row0 in enumerate(rows):
        r=dict(row0); rawline=str(r.get('raw_line') or r.get('message') or r); ts=r.get('timestamp_utc') or r.get('timestamp') or r.get('time')
        eid=str(r.get('id') or uuid.uuid4()); base={'id':eid,'original_timestamp':str(ts) if ts is not None else None,'source_artifact':r.get('source_artifact') or r.get('source_ref') or filename,'raw_line':rawline,'row_number':idx+1}
        try:
            if ts is None or str(ts).strip()=='': raise ValueError('Missing timestamp')
            parsed=dt.parse(str(ts)); assumed=parsed.tzinfo is None
            parsed=parsed.replace(tzinfo=timezone.utc) if assumed else parsed.astimezone(timezone.utc)
            stamp=parsed.isoformat().replace('+00:00','Z')
        except Exception as e:
            unseq.append({**base,'reason':'missing_or_invalid_timestamp','detail':str(e)[:120]}); continue
        typ=str(r.get('source') or r.get('event_type') or r.get('type') or '').lower()
        if not typ: typ=next((k for k in SOURCES if k in rawline.lower()),'process')
        source=next((v for k,v in SOURCES.items() if k in typ),typ if typ in SOURCES.values() else 'process_start')
        target=str(r.get('target') or r.get('domain') or r.get('ip') or r.get('permission') or r.get('file') or '')
        ev={**base,'timestamp_utc':stamp,'timestamp_assumption':'naive_assumed_utc' if assumed else 'timezone_explicit','source':source,'actor_pkg':r.get('actor_pkg') or r.get('package') or r.get('package_name'),'target':target,'severity':r.get('severity') or ('high' if source in ('network_http','sms_event') else 'medium'),'is_correlated':False,'is_duplicate':False}
        # Exact normalized duplicate fingerprint; preserve every row and mark later copies.
        key=hashlib.sha256(json.dumps([stamp,source,ev['actor_pkg'],target,rawline],ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
        if key in duplicates: ev['is_duplicate']=True; ev['duplicate_of']=duplicates[key]
        else: duplicates[key]=eid
        out.append(ev)
    out.sort(key=lambda e:e['timestamp_utc'])
    groups={}
    for e in out:
        if e.get('is_duplicate'): groups.setdefault(e['duplicate_of'],[]).append(e['id'])
    duplicate_groups=[{'original_event_id':origin,'duplicate_event_ids':ids,'count':len(ids)+1} for origin,ids in groups.items()]
    return {'events':out,'unsequenced':unseq,'duplicate_groups':duplicate_groups,'warning':None if out or unseq else 'No event records found.'}
