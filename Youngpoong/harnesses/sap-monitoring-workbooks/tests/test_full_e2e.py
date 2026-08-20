import hashlib, json, subprocess
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.drawing.image import Image

H=Path(__file__).parents[1]; CLI=H/'bin/sap-monitoring-workbooks.js'; FIX=H/'tests/fixtures'; ART=H/'tests/artifacts'
def run(*args,cwd='/'):
    p=subprocess.run([str(CLI),*map(str,args)],cwd=cwd,text=True,capture_output=True)
    lines=p.stdout.strip().splitlines(); assert len(lines)==1,(p.stdout,p.stderr); return p,json.loads(lines[0])
def test_full_build_validate_render_workflow():
    x=ART/'e2e-monitoring.xlsx'; pdf=ART/'e2e-monitoring.pdf'; x.unlink(missing_ok=True); pdf.unlink(missing_ok=True)
    p,b=run('build-workbook','--source-bundle',FIX/'source-bundle.json','--mapping',FIX/'mapping.json','--output',x); assert p.returncode==0 and b['ok'] and b['rowCounts']=={'summary':2,'details':2}
    wb=load_workbook(x); assert wb.sheetnames==['Summary','Details']; assert wb['Summary']['A2'].value=='ACCESS-01'
    p,v=run('validate-workbook','--input',x,'--expected',FIX/'expected.json'); assert p.returncode==0 and v['ok']; assert not v['externalLinkMembers'] and not v['vbaMembers'] and not v['hiddenSheets']
    p,r=run('render-workbook','--input',x,'--output',pdf); assert p.returncode==0 and r['ok'] and r['usedRealApp'] and r['backend']=='libreoffice-headless'
    data=pdf.read_bytes(); assert data.startswith(b'%PDF-') and b'%%EOF' in data[-2048:] and hashlib.sha256(data).hexdigest()==r['sha256']; print(f'\n  XLSX: {x} ({x.stat().st_size:,} bytes)\n  PDF: {pdf} ({pdf.stat().st_size:,} bytes)')
def test_build_embeds_declared_evidence_image():
    x=ART/'e2e-image.xlsx'; x.unlink(missing_ok=True)
    p,b=run('build-workbook','--source-bundle',FIX/'source-bundle-images.json','--mapping',FIX/'mapping.json','--output',x)
    assert p.returncode==0 and b['ok'] and b['imageCount']==1
    assert len(b['imageSources'])==1
    source=b['imageSources'][0]
    assert source['stableSheetId']=='summary' and source['anchor']=='A10'
    assert source['sha256']==hashlib.sha256((FIX/'evidence.png').read_bytes()).hexdigest()
    assert source['captureKind']=='windows-full-desktop' and source['taskbarClockVisible'] is True
    assert source['capturedAt']=='2026-05-04T12:18:13+09:00' and source['timezone']=='Asia/Seoul'
    assert all('path' not in source for source in b['imageSources'])
    wb=load_workbook(x); images=wb['Summary']._images; assert len(images)==1
    assert images[0].anchor._from.col==0 and images[0].anchor._from.row==9
    assert images[0].anchor.ext.cx==320*9525 and images[0].anchor.ext.cy==180*9525
def test_validation_detects_hidden_content():
    x=ART/'hidden.xlsx'; wb=load_workbook(FIX/'sanitized-template.xlsx'); wb['Details'].sheet_state='hidden'; wb.save(x)
    p,d=run('validate-workbook','--input',x); assert p.returncode==0 and d['ok'] is False and any(i['code']=='HIDDEN_SHEETS_PRESENT' for i in d['issues'])
def test_validation_detects_formula_and_reconciliation_mismatch():
    x=ART/'formula.xlsx'; wb=load_workbook(FIX/'sanitized-template.xlsx'); wb['Summary']['D2']='=1+1'; wb.save(x)
    p,d=run('validate-workbook','--input',x,'--expected',FIX/'expected.json'); assert p.returncode==0 and d['ok'] is False; codes={i['code'] for i in d['issues']}; assert {'FORMULAS_PRESENT','ROW_RECONCILIATION_FAILED'} & codes
def test_render_refuses_implicit_overwrite():
    pdf=ART/'exists.pdf'; pdf.write_bytes(b'%PDF-existing%%EOF')
    p,d=run('render-workbook','--input',FIX/'sanitized-template.xlsx','--output',pdf); assert p.returncode!=0 and d['code']=='OUTPUT_EXISTS'

def test_validate_cts_workbook_rejects_untagged_or_misplaced_images():
    x=ART/'cts-placement.xlsx'; wb=Workbook(); evidence=wb.active; evidence.title='증빙'; detail=wb.create_sheet('YPDK900001')
    evidence.add_image(Image(FIX/'evidence.png'),'A1'); wb.save(x)
    p,d=run('validate-workbook','--input',x,'--workbook-id','cts')
    assert p.returncode==0 and not d['ok']
    assert any(i['code']=='CTS_EVIDENCE_PLACEMENT_INVALID' for i in d['issues'])
    wb=load_workbook(x); wb['YPDK900001'].add_image(Image(FIX/'evidence.png'),'A1'); wb.save(x)
    p,d=run('validate-workbook','--input',x,'--workbook-id','cts')
    assert p.returncode==0 and d['ok'] is False
    assert any(i['code']=='CTS_EVIDENCE_PLACEMENT_INVALID' for i in d['issues'])
    x.unlink(missing_ok=True)
