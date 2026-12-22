import io,zipfile
try:
    from backend.analyzers import apk_parser
except ModuleNotFoundError:
    from analyzers import apk_parser

def test_zip_fallback_extracts_static_leads_and_hash(monkeypatch):
    monkeypatch.setattr(apk_parser,'_androguard',lambda raw,meta: False)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        z.writestr('AndroidManifest.xml','<manifest package="org.example.app" android:versionName="2"><uses-permission android:name="android.permission.ACCESS_FINE_LOCATION"/></manifest>')
        z.writestr('classes.dex','android_id getDeviceId http://c2.example/gate')
    result=apk_parser.analyze_apk(buf.getvalue(),'fixture.apk')
    assert result['package_name']=='org.example.app'
    assert result['sha256']
    assert any(x['id']=='BD-001' for x in result['behavior_indicators'])
    bd2=next(x for x in result['behavior_indicators'] if x['id']=='BD-002')
    assert bd2['status']=='PERMISSION_ONLY'
    assert any(x['value']=='http://c2.example/gate' for x in result['iocs'])
    assert not any(x['value']=='org.example.app' for x in result['iocs'])
