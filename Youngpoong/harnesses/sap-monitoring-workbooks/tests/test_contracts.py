import json, os, stat, subprocess
from pathlib import Path
import pytest

H=Path(__file__).parents[1]; CLI=H/'bin/sap-monitoring-workbooks.js'; FIX=H/'tests/fixtures'
def run(*args,cwd='/tmp'):
    p=subprocess.run([str(CLI),*map(str,args)],cwd=cwd,text=True,capture_output=True)
    lines=p.stdout.strip().splitlines(); assert len(lines)==1, (p.stdout,p.stderr)
    return p,json.loads(lines[0])
def walk(x):
    if isinstance(x,dict):
        yield x
        for v in x.values(): yield from walk(v)
    elif isinstance(x,list):
        for v in x: yield from walk(v)

def test_manifest_contract_and_commands():
    m=json.loads((H/'harness.json').read_text()); assert m['schemaVersion']==1; assert m['kind']=='openclaw.harness.v1'; assert set(m['commands'])=={'verify','inspect-template','validate-evidence-image','build-workbook','validate-workbook','render-workbook'}
def test_exact_safety_classes():
    c=json.loads((H/'harness.json').read_text())['commands']; assert c['verify']['safetyClasses']==['readOnly']; assert c['inspect-template']['safetyClasses']==['readOnly']; assert c['validate-evidence-image']['safetyClasses']==['readOnly']; assert c['build-workbook']['safetyClasses']==['writeSafe']; assert c['validate-workbook']['safetyClasses']==['readOnly']; assert c['render-workbook']['safetyClasses']==['writeSafe']
def test_input_schemas_strict_and_no_descriptions():
    m=json.loads((H/'harness.json').read_text());
    for c in m['commands'].values():
        assert c['inputSchema']['additionalProperties'] is False
        assert all('description' not in n for n in walk(c['inputSchema']))
def test_output_roots_under_workspace():
    roots=json.loads((H/'harness.json').read_text())['execution']['allowedOutputRoots']; assert roots and all(x.startswith('${workspace}/') for x in roots)
def test_entrypoint_executable_and_arbitrary_cwd():
    assert CLI.stat().st_mode & stat.S_IXUSR; p,d=run('verify'); assert p.returncode==0 and d['ok'] and d['command']=='verify'
def test_unknown_command_is_nonzero_json_failure():
    p,d=run('nope'); assert p.returncode!=0 and d['ok'] is False and d['errors']
def test_missing_required_arg_is_nonzero_json_failure():
    p,d=run('inspect-template'); assert p.returncode!=0 and d['ok'] is False
def test_path_traversal_rejected():
    p,d=run('build-workbook','--source-bundle',FIX/'source-bundle.json','--mapping',FIX/'mapping.json','--output','/tmp/escaped.xlsx'); assert p.returncode!=0 and d['code']=='PATH_OUTSIDE_ALLOWED_ROOT'
def test_inspect_sanitized_template():
    p,d=run('inspect-template','--input',FIX/'sanitized-template.xlsx'); assert p.returncode==0 and d['ok'] and [s['title'] for s in d['inventory']['sheets']]==['Summary','Details']
def test_validate_full_desktop_evidence_contract():
    p,d=run('validate-evidence-image','--input',FIX/'evidence.png','--metadata',FIX/'evidence-metadata.json')
    assert p.returncode==0 and d['ok'] and d['capture']['taskbarClockVisible'] is True
def test_malformed_xlsx_rejected(tmp_path):
    bad=H/'tests/artifacts/bad.xlsx'; bad.write_bytes(b'not-a-zip')
    p,d=run('inspect-template','--input',bad); assert p.returncode!=0 and d['ok'] is False; bad.unlink()
def test_fail_closed_unknown_mapping_key():
    bad=H/'tests/artifacts/bad-map.json'; x=json.loads((FIX/'mapping.json').read_text()); x['surprise']=True; bad.write_text(json.dumps(x))
    out=H/'tests/artifacts/bad-map.xlsx'; p,d=run('build-workbook','--source-bundle',FIX/'source-bundle.json','--mapping',bad,'--output',out); assert p.returncode!=0 and d['code']=='INVALID_MAPPING'; bad.unlink()

@pytest.mark.parametrize(('image','code'),[
    ({'path':'/workspace/../tmp/evidence.png','anchor':'A10'},'PATH_OUTSIDE_ALLOWED_ROOT'),
    ({'path':'/workspace/harnesses/sap-monitoring-workbooks/tests/fixtures/missing.png','anchor':'A10'},'IMAGE_NOT_FOUND'),
    ({'path':'/workspace/harnesses/sap-monitoring-workbooks/tests/fixtures/source-bundle.json','anchor':'A10'},'INVALID_FILE_TYPE'),
    ({'path':'/workspace/harnesses/sap-monitoring-workbooks/tests/fixtures/evidence.png','anchor':'A10','surprise':True},'INVALID_SOURCE_IMAGE'),
])
def test_source_image_contract_rejects_unsafe_inputs(image,code):
    bad=H/'tests/artifacts/bad-images.json'; data=json.loads((FIX/'source-bundle.json').read_text()); data['sheets'][0]['images']=[image]; bad.write_text(json.dumps(data))
    out=H/'tests/artifacts/bad-images.xlsx'; out.unlink(missing_ok=True)
    try:
        p,d=run('build-workbook','--source-bundle',bad,'--mapping',FIX/'mapping.json','--output',out)
        assert p.returncode!=0 and d['code']==code and not out.exists()
    finally: bad.unlink(missing_ok=True); out.unlink(missing_ok=True)

def test_source_image_contract_rejects_invalid_anchor():
    bad=H/'tests/artifacts/bad-anchor.json'; data=json.loads((FIX/'source-bundle.json').read_text()); metadata=json.loads((FIX/'evidence-metadata.json').read_text()); data['sheets'][0]['images']=[{'path':str(FIX/'evidence.png'),'anchor':'A0',**metadata}]; bad.write_text(json.dumps(data))
    out=H/'tests/artifacts/bad-anchor.xlsx'; p,d=run('build-workbook','--source-bundle',bad,'--mapping',FIX/'mapping.json','--output',out)
    assert p.returncode!=0 and d['code']=='INVALID_IMAGE_ANCHOR'; bad.unlink(); out.unlink(missing_ok=True)

def test_source_image_contract_requires_taskbar_clock_metadata():
    bad=H/'tests/artifacts/missing-clock.json'; data=json.loads((FIX/'source-bundle.json').read_text()); data['sheets'][0]['images']=[{'path':str(FIX/'evidence.png'),'anchor':'A10'}]; bad.write_text(json.dumps(data))
    out=H/'tests/artifacts/missing-clock.xlsx'; out.unlink(missing_ok=True)
    try:
        p,d=run('build-workbook','--source-bundle',bad,'--mapping',FIX/'mapping.json','--output',out)
        assert p.returncode!=0 and d['code']=='EVIDENCE_CAPTURE_METADATA_REQUIRED' and not out.exists()
    finally: bad.unlink(missing_ok=True); out.unlink(missing_ok=True)

def cts_files(images_by_sheet, request_ids=None):
    meta=json.loads((FIX/'evidence-metadata.json').read_text())
    sap_image={'path':str(FIX/'evidence.png'),'anchor':'A1','imageRole':'sap-stms-evidence',**meta}
    groupware_image={'path':str(FIX/'evidence.png'),'anchor':'A10','imageRole':'groupware-document','provenanceSource':'groupware','provenanceDocumentId':'GW-APR-001','provenanceCapturedAt':'2026-04-30T17:30:00+09:00'}
    request_ids=request_ids or ['YPDK900001']
    mapping={'workbookId':'cts','sheets':[
        {'stableSheetId':'summary','title':'CTS 리스트','headers':['Value']},
        {'stableSheetId':'evidence','title':'증빙','headers':['Value']},
        *[{'stableSheetId':f'detail-{i}','title':rid,'headers':['Value']} for i,rid in enumerate(request_ids)],
    ]}
    sheets=[{'stableSheetId':'summary','rows':[{'Value':'summary'}]},{'stableSheetId':'evidence','rows':[{'Value':'evidence'}]}]
    for i,rid in enumerate(request_ids): sheets.append({'stableSheetId':f'detail-{i}','rows':[{'Value':rid}]})
    by_sid={'summary':'summary','evidence':'evidence',**{rid:f'detail-{i}' for i,rid in enumerate(request_ids)}}
    for title in images_by_sheet:
        sid=by_sid.get(title,title)
        target=next(x for x in sheets if x['stableSheetId']==sid)
        target['images']=[dict(sap_image if sid in {'summary','evidence'} else groupware_image)]
    bundle={'bundleVersion':1,'workbookId':'cts','requestIds':request_ids,'sheets':sheets}
    mp=H/'tests/artifacts/cts-map.json'; bp=H/'tests/artifacts/cts-bundle.json'
    mp.write_text(json.dumps(mapping,ensure_ascii=False)); bp.write_text(json.dumps(bundle,ensure_ascii=False))
    return mp,bp

def test_cts_build_accepts_sap_evidence_and_tagged_groupware_detail_images():
    mp,bp=cts_files({'evidence'}); out=H/'tests/artifacts/cts-valid.xlsx'; out.unlink(missing_ok=True)
    try:
        p,d=run('build-workbook','--source-bundle',bp,'--mapping',mp,'--output',out)
        assert p.returncode==0 and d['ok'] and d['imageCount']==1
        assert d['evidencePlacement']['designatedSheet']=='증빙'
        assert d['evidencePlacement']['placement']=={'CTS 리스트':0,'증빙':1,'YPDK900001':0}
    finally: mp.unlink(missing_ok=True); bp.unlink(missing_ok=True); out.unlink(missing_ok=True)

@pytest.mark.parametrize('sheets',({'summary','evidence'},set()))
def test_cts_build_rejects_missing_or_misplaced_images(sheets):
    mp,bp=cts_files(sheets); out=H/'tests/artifacts/cts-invalid.xlsx'; out.unlink(missing_ok=True)
    try:
        p,d=run('build-workbook','--source-bundle',bp,'--mapping',mp,'--output',out)
        assert p.returncode!=0 and d['code']=='CTS_EVIDENCE_PLACEMENT_INVALID' and not out.exists()
    finally: mp.unlink(missing_ok=True); bp.unlink(missing_ok=True); out.unlink(missing_ok=True)

def test_cts_april_shape_supports_variable_request_detail_count_and_groupware_captures():
    ids=['YPDK240401','YPDK240402','YPDK240419']
    mp,bp=cts_files({'evidence',*ids},ids); out=H/'tests/artifacts/cts-april-final-shape.xlsx'; out.unlink(missing_ok=True)
    try:
        p,d=run('build-workbook','--source-bundle',bp,'--mapping',mp,'--output',out)
        assert p.returncode==0 and d['sheetCount']==5
        assert d['evidencePlacement']['detailSheetCount']==3 and d['evidencePlacement']['groupwareImageCount']==3
        p,d=run('validate-workbook','--input',out,'--workbook-id','cts')
        assert p.returncode==0 and d['ok']
    finally: mp.unlink(missing_ok=True); bp.unlink(missing_ok=True); out.unlink(missing_ok=True)

def test_cts_rejects_untagged_groupware_image_and_request_id_mismatch():
    mp,bp=cts_files({'evidence','YPDK900001'}); data=json.loads(bp.read_text()); data['requestIds']=['YPDK900002']; bp.write_text(json.dumps(data))
    out=H/'tests/artifacts/cts-mismatch.xlsx'; out.unlink(missing_ok=True)
    try:
        p,d=run('build-workbook','--source-bundle',bp,'--mapping',mp,'--output',out)
        assert p.returncode!=0 and d['code']=='CTS_DETAIL_SHEETS_INVALID'
    finally: mp.unlink(missing_ok=True); bp.unlink(missing_ok=True); out.unlink(missing_ok=True)

def test_cts_list_official_numbers_exact_detail_and_association_parity():
    from openpyxl import Workbook
    out=H/'tests/artifacts/cts-list-numbers.xlsx'; manifest=H/'tests/artifacts/cts-associations.json'
    canonical=['전산작업의뢰서','전산작업보고서','전산작업처리서']; headers=['요청',*canonical]
    def make(list_values,detail_values,rid='YPDK900001'):
        wb=Workbook(); ws=wb.active; ws.title='CTS 리스트'; ws.append(headers); ws.append([rid,*list_values])
        ev=wb.create_sheet('증빙'); ev.append(['Value'])
        d=wb.create_sheet(rid); d.append(headers); d.append([rid,*detail_values]); wb.save(out)
    expected=['의뢰-1','보고-1','처리-1']; make(expected,expected)
    manifest.write_text(json.dumps({'parity':{'YPDK900001':{'records':[{'classification':t,'officialDocumentNumber':v} for t,v in zip(canonical,expected)]}}},ensure_ascii=False))
    try:
        p,d=run('validate-workbook','--input',out,'--workbook-id','cts','--association-manifest',manifest)
        # Image placement is independently invalid in this minimal fixture, but number parity is clean.
        assert not [x for x in d['issues'] if x['code']=='CTS_LIST_OFFICIAL_NUMBER_MISMATCH']
        for bad in (['',expected[1],expected[2]], ['extra',expected[1],expected[2]], ['wrong',expected[1],expected[2]]):
            make(bad,expected); p,d=run('validate-workbook','--input',out,'--workbook-id','cts','--association-manifest',manifest)
            assert any(x['code']=='CTS_LIST_OFFICIAL_NUMBER_MISMATCH' for x in d['issues'])
        make(['bad','',''],['','',''],'YPDK900000'); manifest.write_text(json.dumps({'parity':{'YPDK900000':{'records':[]}}}))
        p,d=run('validate-workbook','--input',out,'--workbook-id','cts','--association-manifest',manifest)
        assert any(x['code']=='CTS_LIST_OFFICIAL_NUMBER_MISMATCH' for x in d['issues'])
    finally: out.unlink(missing_ok=True); manifest.unlink(missing_ok=True)
