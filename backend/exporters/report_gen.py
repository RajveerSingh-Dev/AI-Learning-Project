import hashlib,json,html
from datetime import datetime,timezone
def report(case):
 payload=json.dumps(case,sort_keys=True,default=str); digest=hashlib.sha256(payload.encode()).hexdigest()
 md=f"# ChronoAPK Forensic Report\n\n- Case: {case.get('case_name')}\n- Generated UTC: {datetime.now(timezone.utc).isoformat()}\n- Chain-of-custody SHA-256: `{digest}`\n- APK SHA-256: `{case.get('apk',{}).get('sha256','N/A')}`\n- Risk score: {case.get('apk',{}).get('risk_score',0)}/100\n\n## Timeline events\n"+'\n'.join(f"- {e.get('timestamp_utc')} | {e.get('source')} | {e.get('target')}" for e in case.get('events',[]))
 return {'json':case,'markdown':md,'html':'<!doctype html><meta charset="utf-8"><title>ChronoAPK Report</title><pre>'+html.escape(md)+'</pre>','report_sha256':digest}
