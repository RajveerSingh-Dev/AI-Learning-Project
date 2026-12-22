import sqlite3, json, uuid
from datetime import datetime, timezone
from pathlib import Path
DB_PATH = Path(__file__).resolve().parent / 'chronoapk.sqlite3'
def connect():
    c=sqlite3.connect(DB_PATH); c.row_factory=sqlite3.Row; return c
def init_db():
    with connect() as c:
        c.executescript('''CREATE TABLE IF NOT EXISTS cases(id TEXT PRIMARY KEY,case_name TEXT,created_at_utc TEXT,apk_filename TEXT,apk_sha256 TEXT,package_name TEXT,risk_score INTEGER,summary_json TEXT); CREATE TABLE IF NOT EXISTS apk_iocs(id TEXT PRIMARY KEY,case_id TEXT,ioc_type TEXT,value TEXT,severity TEXT,category TEXT,source_location TEXT); CREATE TABLE IF NOT EXISTS timeline_events(id TEXT PRIMARY KEY,case_id TEXT,timestamp_utc TEXT,event_type TEXT,actor_pkg TEXT,target TEXT,severity TEXT,is_correlated INTEGER,raw_payload TEXT); CREATE TABLE IF NOT EXISTS correlations(id TEXT PRIMARY KEY,case_id TEXT,chain_title TEXT,confidence REAL,start_utc TEXT,end_utc TEXT,evidence_event_ids_json TEXT,explanation TEXT);''')
def save_case(name, apk, events=None, chains=None):
    events=events or []; chains=chains or []; cid=apk.get('case_id') or str(uuid.uuid4()); now=datetime.now(timezone.utc).isoformat()
    summary={k:v for k,v in apk.items() if k not in ('iocs','components','permissions','certificate')}
    with connect() as c:
        c.execute('INSERT OR REPLACE INTO cases VALUES(?,?,?,?,?,?,?,?)',(cid,name,now,apk.get('filename'),apk.get('sha256'),apk.get('package_name'),apk.get('risk_score',0),json.dumps(apk)))
        for i in apk.get('iocs',[]): c.execute('INSERT INTO apk_iocs VALUES(?,?,?,?,?,?,?)',(str(uuid.uuid4()),cid,i['type'],i['value'],i.get('severity','medium'),i.get('category',''),i.get('source_location','')))
        for e in events: c.execute('INSERT OR REPLACE INTO timeline_events VALUES(?,?,?,?,?,?,?,?,?)',(e['id'],cid,e['timestamp_utc'],e['source'],e.get('actor_pkg'),e.get('target'),e.get('severity','info'),int(e.get('is_correlated',False)),json.dumps(e)))
        for ch in chains: c.execute('INSERT INTO correlations VALUES(?,?,?,?,?,?,?,?)',(str(uuid.uuid4()),cid,ch['title'],ch['confidence'],ch['start_utc'],ch['end_utc'],json.dumps(ch['event_ids']),ch['explanation']))
    return cid
def list_cases():
    with connect() as c: return [dict(x) for x in c.execute('SELECT * FROM cases ORDER BY created_at_utc DESC')]
def get_case(cid):
    with connect() as c:
        row=c.execute('SELECT * FROM cases WHERE id=?',(cid,)).fetchone()
        if not row:return None
        out=dict(row); out['apk']=json.loads(out.pop('summary_json')); out['events']=[json.loads(x['raw_payload']) for x in c.execute('SELECT raw_payload FROM timeline_events WHERE case_id=? ORDER BY timestamp_utc',(cid,))]; out['correlations']=[dict(x) for x in c.execute('SELECT * FROM correlations WHERE case_id=?',(cid,))]; return out
