try:
    from backend.analyzers.risk_scorer import score
except ModuleNotFoundError:
    from analyzers.risk_scorer import score

def test_fully_qualified_permissions_trigger_combination_rule():
    risk,hits=score({'permissions':['android.permission.BIND_ACCESSIBILITY_SERVICE','android.permission.SYSTEM_ALERT_WINDOW'],'api_calls':[],'iocs':[],'behavior_indicators':[]})
    assert risk>=25
    assert any('Accessibility' in x['rule'] for x in hits)

def test_static_bd_indicators_are_explainable():
    risk,hits=score({'permissions':[],'api_calls':[],'iocs':[],'behavior_indicators':[{'id':'BD-001'}]})
    assert risk==8
    assert hits[0]['rule'].startswith('BD-001')
