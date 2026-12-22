try:
    from backend.analyzers.timeline_parser import parse_logs
except ModuleNotFoundError:
    from analyzers.timeline_parser import parse_logs

def test_offsets_are_normalized_and_original_retained():
    result=parse_logs('[{"timestamp":"2026-03-01T12:00:00+05:30","type":"dns","target":"x.test","message":"q"}]','x.json')
    ev=result['events'][0]
    assert ev['timestamp_utc']=='2026-03-01T06:30:00Z'
    assert ev['original_timestamp']=='2026-03-01T12:00:00+05:30'
    assert ev['timestamp_assumption']=='timezone_explicit'

def test_invalid_timestamp_preserved_in_unsequenced_bucket():
    result=parse_logs('[{"timestamp":"bad","message":"keep me","source_ref":"phone.csv"}]','x.json')
    assert not result['events']
    assert result['unsequenced'][0]['raw_line']=='keep me'
    assert result['unsequenced'][0]['source_artifact']=='phone.csv'

def test_duplicates_are_flagged_not_deleted():
    data='[{"timestamp":"2026-03-01T12:00:00Z","type":"dns","target":"x.test","message":"q"},{"timestamp":"2026-03-01T12:00:00Z","type":"dns","target":"x.test","message":"q"}]'
    result=parse_logs(data,'x.json')
    assert len(result['events'])==2
    assert result['events'][1]['is_duplicate']
    assert result['duplicate_groups'][0]['count']==2

def test_naive_timestamp_annotated_as_assumed_utc():
    result=parse_logs('[{"timestamp":"2026-03-01 12:00:00","message":"line"}]','x.json')
    assert result['events'][0]['timestamp_assumption']=='naive_assumed_utc'
