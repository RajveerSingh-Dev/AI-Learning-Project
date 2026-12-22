def score(data):
 p={x.rsplit('.',1)[-1].upper() for x in data.get('permissions',[])}; apis=set(data.get('api_calls',[])); hits=[]; n=0
 def add(label, points, why):
  nonlocal n; n+=points; hits.append({'rule':label,'points':points,'explanation':why})
 if 'BIND_ACCESSIBILITY_SERVICE' in p and 'SYSTEM_ALERT_WINDOW' in p:add('Accessibility + overlay',25,'Combined screen access and overlay capability can support credential theft.')
 if len(p & {'READ_SMS','RECEIVE_SMS','READ_CALL_LOG','READ_CONTACTS'})>=3 and data.get('boot_receiver'):add('Stalkerware collection + persistence',20,'Sensitive communications/contact access paired with boot persistence.')
 if data.get('certificate',{}).get('self_signed'):add('Self-signed certificate',10,'Signer is self-signed; common in repackaged or test builds.')
 if {'DexClassLoader','PathClassLoader'} & apis:add('Dynamic code loading',15,'Can load executable code after installation.')
 for indicator in data.get('behavior_indicators',[]):
  if indicator.get('id')=='BD-001': add('BD-001 potential device identifier access',8,'Static indicators for device-identifier access; not proof of runtime collection.')
  if indicator.get('id')=='BD-002': add('BD-002 potential location access',8,'Location API/permission indicators; not proof of runtime location collection.')
 if any(x.get('type') in ('ip','url') and (x.get('value','').startswith('http://') or x.get('type')=='ip') for x in data.get('iocs',[])):add('Direct endpoint / cleartext URL',15,'Hard-coded IP or unencrypted endpoint warrants review.')
 return min(100,n),hits
