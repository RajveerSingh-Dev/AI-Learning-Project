from fastapi import FastAPI,UploadFile,File,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pathlib import Path
import json,uuid
from database import init_db,save_case,list_cases,get_case
from analyzers.apk_parser import analyze_apk
from analyzers.timeline_parser import parse_logs
from analyzers.correlator import correlate
from exporters.report_gen import report
app=FastAPI(title='ChronoAPK',version='1.0.0'); app.add_middleware(CORSMiddleware,allow_origins=['*'],allow_methods=['*'],allow_headers=['*']); init_db()
@app.get('/api/health')
def health(): return {'status':'ok','offline_mode':True}
@app.post('/api/analyze/apk')
async def apk(file:UploadFile=File(...)):
 raw=await file.read()
 if len(raw)>100*1024*1024: raise HTTPException(413,'APK exceeds 100MB limit')
 data=analyze_apk(raw,file.filename or 'upload.apk'); data['case_id']=save_case('APK Analysis',data); return data
@app.post('/api/analyze/timeline')
async def timeline(file:UploadFile=File(...)):
 raw=await file.read(); result=parse_logs(raw,file.filename or 'evidence.txt'); result['count']=len(result['events']); return result
@app.post('/api/correlate')
async def do_correlate(payload:dict):
 apkdata=payload.get('apk') or {}; events=payload.get('events') or []; result=correlate(apkdata,events); score=apkdata.get('risk_score',0)
 if result['chains']: apkdata['risk_score']=min(100,score+15); apkdata.setdefault('risk_hits',[]).append({'rule':'Correlated IOC contact','points':15,'explanation':'Install followed by contact with an embedded IOC within 10 minutes.'})
 cid=save_case(payload.get('case_name','Investigation'),apkdata,events,result['chains']); return {'case_id':cid,'events':events,**result,'risk_score':apkdata.get('risk_score',score)}
@app.post('/api/demo/seed')
def seed():
 base=Path(__file__).resolve().parent.parent/'sample_data'; apkdata=json.loads((base/'demo_apk.json').read_text()); events=json.loads((base/'demo_timeline.json').read_text()); result=correlate(apkdata,events); apkdata['case_id']=save_case('Synthetic Spyware Investigation',apkdata,events,result['chains']); return {'case_id':apkdata['case_id'],'apk':apkdata,'events':events,**result}
@app.get('/api/cases')
def cases(): return list_cases()
@app.get('/api/cases/{cid}')
def case(cid):
 x=get_case(cid)
 if not x: raise HTTPException(404,'Case not found')
 return x
@app.get('/api/cases/{cid}/export')
def export(cid):
 x=get_case(cid)
 if not x: raise HTTPException(404,'Case not found')
 return report(x)
