const API='/api';
export async function request(path,opts={}){
 let r;
 try{r=await fetch(API+path,opts)}catch(e){throw new Error('ChronoAPK could not reach its local analysis service. Confirm the FastAPI backend is running on port 8000, then retry. Details: '+e.message)}
 if(!r.ok){let msg;try{const body=await r.json();msg=body.detail||body.message||JSON.stringify(body)}catch{msg=await r.text()}throw new Error(`Analysis service returned ${r.status}: ${msg||r.statusText}`)}
 return r.json()
}
export async function upload(path,file){
 if(!file)throw new Error('Choose a file first.');
 const f=new FormData();f.append('file',file);
 return request(path,{method:'POST',body:f});
}
