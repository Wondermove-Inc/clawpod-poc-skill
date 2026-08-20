#!/usr/bin/env python3
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, zipfile
import math
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET

from openpyxl import Workbook, load_workbook
from openpyxl.drawing.image import Image
from openpyxl.drawing.spreadsheet_drawing import _check_anchor, SpreadsheetDrawing
from openpyxl.utils.cell import coordinate_to_tuple
from PIL import Image as PILImage, ImageStat

ROOT=Path('/workspace').resolve()
ALLOWED_SUFFIXES={'.xlsx','.xlsm'}
ALLOWED_IMAGE_SUFFIXES={'.png','.jpg','.jpeg'}
EVIDENCE_IMAGE_KEYS={'path','anchor','width','height','imageRole','captureKind','capturedAt','timezone','taskbarVisible','taskbarClockVisible','taskbarClockText','sourceWidth','sourceHeight','provenanceSource','provenanceDocumentId','provenanceCapturedAt','requestId','classification','officialNumber','parentProvenanceChain','caption'}
ISO_CAPTURE_RE=re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$')
CTS_DETAIL_RE=re.compile(r'^YPD[Kk][0-9]+$')
IMAGE_TAG_PREFIX='sap-monitoring-workbooks:'

def emit(obj, code=0):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False, separators=(',',':'))+'\n'); raise SystemExit(code)
def fail(code,message,command=None,**extra): emit({'ok':False,'command':command,'code':code,'message':message,'errors':[{'code':code,'message':message}],**extra},1)
def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
def safe_path(value, role, suffixes=None):
    p=Path(value).expanduser().resolve()
    if p != ROOT and ROOT not in p.parents: fail('PATH_OUTSIDE_ALLOWED_ROOT',f'{role} must be under /workspace')
    if suffixes and p.suffix.lower() not in suffixes: fail('INVALID_FILE_TYPE',f'{role} must use one of {sorted(suffixes)}')
    return p
def read_json(path, role):
    p=safe_path(path,role)
    try: return json.loads(p.read_text('utf-8'))
    except Exception as e: fail('INVALID_JSON',f'{role}: {e}')
def workbook_inventory(p, data_only=False):
    try: wb=load_workbook(p,read_only=False,data_only=data_only,keep_links=True)
    except Exception as e: fail('OPENPYXL_OPEN_FAILED',str(e))
    sheets=[]; formulas=[]; images=[]
    for ws in wb.worksheets:
        fs=[]
        for row in ws.iter_rows():
            for c in row:
                if c.data_type=='f' or (isinstance(c.value,str) and c.value.startswith('=')): fs.append(c.coordinate)
        ims=[]
        for im in getattr(ws,'_images',[]):
            a=im.anchor._from if hasattr(im.anchor,'_from') else None
            tag=None
            try:
                descr=im.anchor.pic.nvPicPr.cNvPr.descr
                if descr.startswith(IMAGE_TAG_PREFIX): tag=json.loads(descr[len(IMAGE_TAG_PREFIX):])
            except Exception: pass
            ims.append({'anchor':f'{a.col+1},{a.row+1}' if a else str(im.anchor),'width':im.width,'height':im.height,'provenanceTag':tag})
        formulas.extend({'sheet':ws.title,'cell':x} for x in fs); images.extend({'sheet':ws.title,**x} for x in ims)
        sheets.append({'title':ws.title,'state':ws.sheet_state,'maxRow':ws.max_row,'maxColumn':ws.max_column,'formulaCount':len(fs),'imageCount':len(ims)})
    names=[]
    for n in wb.defined_names.values(): names.append({'name':n.name,'attrText':n.attr_text,'hidden':bool(n.hidden)})
    return wb,{'sheets':sheets,'formulas':formulas,'images':images,'definedNames':names}
def zip_audit(p):
    issues=[]; members=[]; xml_count=0
    try:
        with zipfile.ZipFile(p) as z:
            bad=z.testzip()
            if bad: issues.append({'code':'ZIP_CRC_ERROR','member':bad})
            members=z.namelist()
            required={'[Content_Types].xml','xl/workbook.xml','xl/_rels/workbook.xml.rels'}
            for x in sorted(required-set(members)): issues.append({'code':'MISSING_OOXML_MEMBER','member':x})
            for n in members:
                q=PurePosixPath(n)
                if n.startswith('/') or '..' in q.parts: issues.append({'code':'UNSAFE_ZIP_MEMBER','member':n})
                if n.endswith(('.xml','.rels')):
                    try: ET.fromstring(z.read(n)); xml_count+=1
                    except Exception as e: issues.append({'code':'INVALID_XML','member':n,'detail':str(e)})
    except Exception as e: fail('INVALID_XLSX_ZIP',str(e))
    return {'memberCount':len(members),'xmlCount':xml_count,'members':members,'issues':issues}
def link_audit(members):
    return {'externalLinkMembers':[x for x in members if x.startswith('xl/externalLinks/')], 'vbaMembers':[x for x in members if x.lower().endswith('vbaproject.bin')]}
def cmd_verify(a):
    lo=shutil.which('libreoffice') or shutil.which('soffice')
    deps={'openpyxl':True,'libreoffice':bool(lo),'python':sys.version.split()[0]}
    emit({'ok':bool(lo),'command':'verify','executionState':'SUCCEEDED' if lo else 'BLOCKED','usedRealApp':False,'offlineOnly':True,'dependencies':deps,'libreoffice':lo,'steps':['python','openpyxl','libreoffice-discovery'],'errors':[] if lo else [{'code':'LIBREOFFICE_NOT_FOUND'}]})
def cmd_inspect(a):
    p=safe_path(a.input,'input',ALLOWED_SUFFIXES)
    if not p.is_file(): fail('INPUT_NOT_FOUND',str(p),'inspect-template')
    za=zip_audit(p); wb,inv=workbook_inventory(p); links=link_audit(za['members']); issues=list(za['issues'])
    if links['externalLinkMembers']: issues.append({'code':'EXTERNAL_LINKS_PRESENT'})
    if links['vbaMembers']: issues.append({'code':'VBA_PRESENT'})
    emit({'ok':not issues,'command':'inspect-template','executionState':'SUCCEEDED' if not issues else 'FAILED','input':str(p),'sha256':sha(p),'size':p.stat().st_size,'zip':{k:v for k,v in za.items() if k!='members'},'inventory':inv,**links,'issues':issues,'errors':issues})
def validate_mapping(mapping,bundle):
    if not isinstance(mapping,dict) or set(mapping)-{'workbookId','sheets','properties'}: fail('INVALID_MAPPING','mapping keys are restricted')
    if not isinstance(mapping.get('sheets'),list) or not mapping['sheets']: fail('INVALID_MAPPING','mapping.sheets must be a non-empty array')
    src={x.get('stableSheetId'):x for x in bundle.get('sheets',[]) if isinstance(x,dict)}; seen=set()
    for m in mapping['sheets']:
        if set(m)-{'stableSheetId','title','headers','columnWidths','freezePane'}: fail('INVALID_MAPPING','unknown sheet mapping key')
        sid=m.get('stableSheetId'); title=m.get('title'); headers=m.get('headers')
        if not sid or sid in seen or sid not in src: fail('INVALID_MAPPING',f'invalid or duplicate stableSheetId: {sid}')
        if not title or len(title)>31 or re.search(r'[\\/*?:\[\]]',title): fail('INVALID_MAPPING',f'invalid sheet title: {title}')
        if not isinstance(headers,list) or not headers or not all(isinstance(x,str) and x for x in headers): fail('INVALID_MAPPING',f'invalid headers: {sid}')
        for row in src[sid].get('rows',[]):
            if not isinstance(row,dict) or set(row)-set(headers): fail('INVALID_SOURCE_ROW',f'row fields do not match headers: {sid}')
        seen.add(sid)
    return src
def validate_evidence_capture(item,p,command):
    required={'captureKind','capturedAt','timezone','taskbarVisible','taskbarClockVisible','taskbarClockText','sourceWidth','sourceHeight'}
    missing=sorted(required-set(item))
    if missing: fail('EVIDENCE_CAPTURE_METADATA_REQUIRED',f'missing evidence capture metadata: {missing}',command)
    if item['captureKind']!='windows-full-desktop':
        fail('FULL_DESKTOP_CAPTURE_REQUIRED','captureKind must be windows-full-desktop',command)
    if item['taskbarVisible'] is not True or item['taskbarClockVisible'] is not True:
        fail('TASKBAR_CLOCK_REQUIRED','Windows taskbar and its clock must be visible',command)
    if not isinstance(item['capturedAt'],str) or not ISO_CAPTURE_RE.fullmatch(item['capturedAt']):
        fail('INVALID_CAPTURE_TIMESTAMP','capturedAt must be ISO-8601 with seconds and timezone',command)
    if not isinstance(item['timezone'],str) or not item['timezone'].strip():
        fail('INVALID_CAPTURE_TIMEZONE','timezone must be a non-empty IANA timezone',command)
    if not isinstance(item['taskbarClockText'],str) or not item['taskbarClockText'].strip():
        fail('TASKBAR_CLOCK_REQUIRED','taskbarClockText must record the visible taskbar date/time',command)
    for key in ('sourceWidth','sourceHeight'):
        if isinstance(item[key],bool) or not isinstance(item[key],int) or item[key]<=0:
            fail('INVALID_SOURCE_DIMENSIONS',f'{key} must be a positive integer',command)
    try:
        with PILImage.open(p) as im:
            actual=im.size
            if actual!=(item['sourceWidth'],item['sourceHeight']):
                fail('SOURCE_DIMENSION_MISMATCH',f'declared source dimensions do not match image: declared={(item["sourceWidth"],item["sourceHeight"])}, actual={actual}',command)
            if im.width<100 or im.height<80:
                fail('FULL_DESKTOP_CAPTURE_REQUIRED','evidence image is too small to be a full desktop capture',command)
            region=im.convert('RGB').crop((max(0,int(im.width*0.78)),max(0,int(im.height*0.86)),im.width,im.height))
            extrema=ImageStat.Stat(region).extrema
            if not extrema or all(lo==hi for lo,hi in extrema):
                fail('TASKBAR_CLOCK_REGION_UNVERIFIABLE','bottom-right taskbar clock region is blank or uniform',command)
    except SystemExit: raise
    except Exception as e: fail('INVALID_SOURCE_IMAGE',f'cannot inspect evidence image: {e}',command)
    if 'width' in item or 'height' in item:
        display_w=float(item.get('width',item['sourceWidth']))
        display_h=float(item.get('height',item['sourceHeight']))
        if abs((display_w/display_h)-(item['sourceWidth']/item['sourceHeight']))>0.01:
            fail('IMAGE_ASPECT_RATIO_CHANGED','evidence image display dimensions must preserve source aspect ratio',command)
    return {'captureKind':item['captureKind'],'capturedAt':item['capturedAt'],'timezone':item['timezone'],'taskbarVisible':True,'taskbarClockVisible':True,'taskbarClockText':item['taskbarClockText'],'sourceWidth':item['sourceWidth'],'sourceHeight':item['sourceHeight']}
def validate_groupware_capture(item,p):
    required={'provenanceSource','provenanceDocumentId','provenanceCapturedAt'}
    missing=sorted(required-set(item))
    if missing: fail('GROUPWARE_PROVENANCE_REQUIRED',f'missing groupware provenance metadata: {missing}','build-workbook')
    if item['provenanceSource']!='groupware': fail('GROUPWARE_PROVENANCE_REQUIRED','provenanceSource must be groupware','build-workbook')
    if not isinstance(item['provenanceDocumentId'],str) or not item['provenanceDocumentId'].strip(): fail('GROUPWARE_PROVENANCE_REQUIRED','provenanceDocumentId must be non-empty','build-workbook')
    if not isinstance(item['provenanceCapturedAt'],str) or not ISO_CAPTURE_RE.fullmatch(item['provenanceCapturedAt']): fail('GROUPWARE_PROVENANCE_REQUIRED','provenanceCapturedAt must be ISO-8601 with seconds and timezone','build-workbook')
    try:
        with PILImage.open(p) as im:
            if im.width<20 or im.height<20: fail('INVALID_SOURCE_IMAGE','groupware capture is too small','build-workbook')
    except SystemExit: raise
    except Exception as e: fail('INVALID_SOURCE_IMAGE',f'cannot inspect groupware image: {e}','build-workbook')
    return {'imageRole':'groupware-document','provenanceSource':'groupware','provenanceDocumentId':item['provenanceDocumentId'],'provenanceCapturedAt':item['provenanceCapturedAt'],**{k:item[k] for k in ('requestId','classification','officialNumber','parentProvenanceChain','caption') if k in item}}

def enforce_cts_bundle_parity(bundle,mapping,source_images):
    contract=bundle.get('evidenceBundle')
    if contract is None: return None
    if not isinstance(contract,dict) or set(contract)-{'captures'} or not isinstance(contract.get('captures'),list):
        fail('CTS_EVIDENCE_BUNDLE_INVALID','evidenceBundle.captures must be an array','build-workbook')
    canonical=['전산작업의뢰서','전산작업보고서','전산작업처리서']; specs={m['title']:m['stableSheetId'] for m in mapping['sheets']}
    report={}; seen=set()
    for rid in bundle.get('requestIds',[]):
        captures=[x for x in contract['captures'] if x.get('requestId')==rid]
        imgs=source_images.get(specs.get(rid,''),[])
        if len(captures)>3 or len(imgs)>3: fail('CTS_MAX_THREE_EXCEEDED',f'{rid} has more than three captures','build-workbook')
        c_types=[x.get('classification') for x in captures]
        i_types=[x['tag'].get('classification') for x in imgs]
        if any(x not in canonical for x in c_types+i_types) or c_types!=sorted(c_types,key=canonical.index) or i_types!=c_types:
            fail('CTS_EVIDENCE_PARITY_FAILED',f'{rid} evidence types/images differ or are not canonical','build-workbook')
        if any(x['tag'].get('requestId')!=rid or x['tag'].get('caption') not in (None,'') for x in imgs):
            fail('CTS_CAPTION_OR_REQUEST_INVALID',f'{rid} captions are forbidden and request IDs must match','build-workbook')
        if any(x.get('documentId') in seen for x in captures): fail('CTS_DUPLICATE_DOCUMENT','documentId duplicated','build-workbook')
        seen.update(x.get('documentId') for x in captures)
        expected_anchors={3:['A10','J10','S10'],2:['A10','J10'],1:['J10'],0:[]}[len(imgs)]
        if [x['anchor'] for x in imgs]!=expected_anchors: fail('CTS_HORIZONTAL_LAYOUT_INVALID',f'{rid} anchors must be horizontal canonical layout','build-workbook')
        report[rid]={'types':c_types,'imageCount':len(imgs),'captions':0,'layout':'horizontal-canonical'}
    extra=[x for x in contract['captures'] if x.get('requestId') not in bundle.get('requestIds',[])]
    if extra: fail('CTS_EVIDENCE_PARITY_FAILED','capture outside request scope','build-workbook')
    return report
def validate_source_images(src,cts=False):
    validated={}; metadata=[]
    for sid,sheet in src.items():
        raw=sheet.get('images',[])
        if not isinstance(raw,list): fail('INVALID_SOURCE_IMAGES',f'images must be an array: {sid}','build-workbook')
        items=[]
        for item in raw:
            if not isinstance(item,dict) or set(item)-EVIDENCE_IMAGE_KEYS:
                fail('INVALID_SOURCE_IMAGE','image keys are restricted','build-workbook')
            if not isinstance(item.get('path'),str) or not item['path']:
                fail('INVALID_SOURCE_IMAGE','image path must be a non-empty string','build-workbook')
            p=safe_path(item['path'],'image source',ALLOWED_IMAGE_SUFFIXES)
            if not p.is_file(): fail('IMAGE_NOT_FOUND','image source does not exist','build-workbook')
            role=item.get('imageRole')
            if cts and role not in {'sap-stms-evidence','groupware-document'}: fail('CTS_IMAGE_ROLE_REQUIRED','CTS images require imageRole sap-stms-evidence or groupware-document','build-workbook')
            capture=validate_groupware_capture(item,p) if role=='groupware-document' else validate_evidence_capture(item,p,'build-workbook')
            if role=='sap-stms-evidence': capture={'imageRole':role,**capture}
            anchor=item.get('anchor')
            if not isinstance(anchor,str) or not re.fullmatch(r'[A-Z]{1,3}[1-9][0-9]*',anchor):
                fail('INVALID_IMAGE_ANCHOR',f'invalid image anchor: {anchor}','build-workbook')
            try: row,col=coordinate_to_tuple(anchor)
            except ValueError: fail('INVALID_IMAGE_ANCHOR',f'invalid image anchor: {anchor}','build-workbook')
            if row>1048576 or col>16384: fail('INVALID_IMAGE_ANCHOR',f'invalid image anchor: {anchor}','build-workbook')
            dimensions={}
            for key in ('width','height'):
                if key in item:
                    value=item[key]
                    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value<=0:
                        fail('INVALID_SOURCE_IMAGE',f'image {key} must be a positive finite number','build-workbook')
                    dimensions[key]=float(value)
            digest=sha(p)
            items.append({'path':p,'anchor':anchor,'tag':{'sha256':digest,**capture},**dimensions})
            metadata.append({'stableSheetId':sid,'anchor':anchor,'sha256':digest,**capture})
        validated[sid]=items
    return validated,metadata
def enforce_cts_source_placement(mapping,bundle,source_images):
    mapping_id=mapping.get('workbookId'); bundle_id=bundle.get('workbookId')
    if mapping_id!='cts' and bundle_id!='cts': return None
    if mapping_id!='cts' or bundle_id!='cts':
        fail('WORKBOOK_ID_MISMATCH',f'CTS requires workbookId=cts in both mapping and source bundle','build-workbook')
    evidence_specs=[m for m in mapping['sheets'] if m.get('title')=='증빙']
    if len(evidence_specs)!=1:
        fail('CTS_EVIDENCE_SHEET_REQUIRED','CTS mapping must contain exactly one sheet titled 증빙','build-workbook',evidenceSheetCount=len(evidence_specs))
    evidence_sid=evidence_specs[0]['stableSheetId']
    titles=[m['title'] for m in mapping['sheets']]; details=[x for x in titles if CTS_DETAIL_RE.fullmatch(x)]
    invalid=[x for x in titles if x not in {'CTS 리스트','증빙'} and not CTS_DETAIL_RE.fullmatch(x)]
    request_ids=bundle.get('requestIds')
    if invalid or (request_ids is not None and (not isinstance(request_ids,list) or request_ids!=details or len(set(request_ids))!=len(request_ids))):
        fail('CTS_DETAIL_SHEETS_INVALID','CTS detail sheets must be the ordered unique requestIds and match ^YPD[Kk][0-9]+$','build-workbook',detailSheets=details,requestIds=request_ids,invalidSheets=invalid)
    by_title={m['title']:source_images.get(m['stableSheetId'],[]) for m in mapping['sheets']}; placement={k:len(v) for k,v in by_title.items()}
    evidence_roles=[x['tag'].get('imageRole') for x in by_title.get('증빙',[])]
    list_count=len(by_title.get('CTS 리스트',[]))
    bad_detail=[{'sheet':title,'role':x['tag'].get('imageRole')} for title in details for x in by_title[title] if x['tag'].get('imageRole')!='groupware-document']
    if evidence_roles!=['sap-stms-evidence'] or list_count or bad_detail:
        fail('CTS_EVIDENCE_PLACEMENT_INVALID','CTS requires one SAP STMS evidence image only on 증빙; CTS 리스트 forbids images; detail sheets allow only tagged groupware documents','build-workbook',evidenceSheet='증빙',evidenceRoles=evidence_roles,ctsListImageCount=list_count,invalidDetailImages=bad_detail,placement=placement)
    return {'workbookId':'cts','designatedSheet':'증빙','requiredImageCount':1,'actualImageCount':1,'detailSheetCount':len(details),'groupwareImageCount':sum(placement[x] for x in details),'placement':placement}
def validate_cts_inventory(inv):
    evidence_sheets=[s for s in inv['sheets'] if s['title']=='증빙']
    placement={s['title']:s['imageCount'] for s in inv['sheets']}
    images_on_other=[x for x in inv['images'] if x['sheet']!='증빙']
    issues=[]
    if len(evidence_sheets)!=1:
        issues.append({'code':'CTS_EVIDENCE_SHEET_REQUIRED','expected':1,'actual':len(evidence_sheets)})
    evidence_count=sum(1 for x in inv['images'] if x['sheet']=='증빙')
    evidence=[x for x in inv['images'] if x['sheet']=='증빙']; details=[s['title'] for s in inv['sheets'] if CTS_DETAIL_RE.fullmatch(s['title'])]
    bad=[x for x in inv['images'] if x['sheet']=='CTS 리스트' or (x['sheet'] in details and (x.get('provenanceTag') or {}).get('imageRole')!='groupware-document') or x['sheet'] not in {'증빙','CTS 리스트',*details}]
    evidence_ok=len(evidence)==1 and (evidence[0].get('provenanceTag') or {}).get('imageRole')=='sap-stms-evidence'
    if not evidence_ok or bad:
        issues.append({'code':'CTS_EVIDENCE_PLACEMENT_INVALID','evidenceSheet':'증빙','expectedEvidenceImageCount':1,'actualEvidenceImageCount':evidence_count,'invalidImages':bad,'placement':placement})
    return {'workbookId':'cts','designatedSheet':'증빙','requiredImageCount':1,'actualImageCount':evidence_count,'imagesOnOtherSheets':images_on_other,'placement':placement,'issues':issues}
def expected_cts_numbers(manifest):
    canonical=['전산작업의뢰서','전산작업보고서','전산작업처리서']
    # A workbook build manifest is the strongest accepted association record,
    # because it includes explicitly approved shared request/document links.
    if isinstance(manifest.get('parity'),dict):
        out={}
        for rid,item in manifest['parity'].items():
            nums={x.get('classification'):x.get('officialDocumentNumber','') for x in item.get('records',[])}
            out[rid]={t:nums.get(t,'') or '' for t in canonical}
        return out
    # Accepted YGW collection manifests are also supported for ordinary
    # selected documents (without later association overrides).
    out={}
    for req in manifest.get('requests',[]):
        docs={x.get('documentId'):x for x in req.get('documents',[]) if x.get('accepted') is True}
        nums={}
        for selected in req.get('selected',[]):
            doc=docs.get(selected.get('documentId'))
            if doc: nums[selected.get('classification')]=doc.get('officialDocumentNumber','')
        out[req.get('requestId')]={t:nums.get(t,'') or '' for t in canonical}
    return out
def validate_cts_list_numbers(wb,association_manifest=None):
    canonical=['전산작업의뢰서','전산작업보고서','전산작업처리서']; issues=[]; report={}
    if 'CTS 리스트' not in wb.sheetnames:
        return {'requests':report,'issues':[{'code':'CTS_LIST_SHEET_REQUIRED'}]}
    ws=wb['CTS 리스트']; headers={ws.cell(1,c).value:c for c in range(1,ws.max_column+1)}
    required={'요청',*canonical}
    if not required.issubset(headers):
        if association_manifest is None:
            return {'requests':report,'issues':[]}
        return {'requests':report,'issues':[{'code':'CTS_LIST_DOCUMENT_COLUMNS_REQUIRED','missing':sorted(required-set(headers))}]}
    manifest_numbers=expected_cts_numbers(association_manifest) if association_manifest else None
    seen=set()
    for row in range(2,ws.max_row+1):
        rid=ws.cell(row,headers['요청']).value
        if rid in (None,''): continue
        rid=str(rid); seen.add(rid)
        actual={t:ws.cell(row,headers[t]).value or '' for t in canonical}
        detail={t:'' for t in canonical}
        if rid not in wb.sheetnames:
            issues.append({'code':'CTS_DETAIL_SHEET_MISSING','requestId':rid})
        else:
            dws=wb[rid]; dh={dws.cell(1,c).value:c for c in range(1,dws.max_column+1)}
            if not required.issubset(dh): issues.append({'code':'CTS_DETAIL_DOCUMENT_COLUMNS_REQUIRED','requestId':rid})
            else: detail={t:dws.cell(2,dh[t]).value or '' for t in canonical}
        expected=(manifest_numbers or {}).get(rid,detail)
        for typ in canonical:
            if actual[typ]!=detail[typ] or (manifest_numbers is not None and actual[typ]!=expected[typ]):
                issues.append({'code':'CTS_LIST_OFFICIAL_NUMBER_MISMATCH','requestId':rid,'classification':typ,'listValue':actual[typ],'detailValue':detail[typ],'associationValue':expected[typ]})
        report[rid]={'list':actual,'detail':detail,'association':expected}
    if manifest_numbers is not None:
        for rid in sorted(set(manifest_numbers)-seen): issues.append({'code':'CTS_LIST_REQUEST_MISSING','requestId':rid})
    return {'requests':report,'issues':issues}
def cmd_validate_evidence(a):
    p=safe_path(a.input,'input',ALLOWED_IMAGE_SUFFIXES)
    if not p.is_file(): fail('INPUT_NOT_FOUND',str(p),'validate-evidence-image')
    metadata=read_json(a.metadata,'metadata')
    if not isinstance(metadata,dict) or set(metadata)-EVIDENCE_IMAGE_KEYS or 'path' in metadata or 'anchor' in metadata:
        fail('INVALID_EVIDENCE_METADATA','metadata keys are restricted','validate-evidence-image')
    capture=validate_evidence_capture(metadata,p,'validate-evidence-image')
    emit({'ok':True,'command':'validate-evidence-image','executionState':'SUCCEEDED','input':str(p),'sha256':sha(p),'capture':capture,'checks':['full-desktop-declaration','iso-second-timestamp','taskbar-visible','clock-visible','source-dimensions','bottom-right-region','aspect-ratio'],'errors':[]})
def cmd_build(a):
    bundle=read_json(a.source_bundle,'source-bundle'); mapping=read_json(a.mapping,'mapping'); src=validate_mapping(mapping,bundle)
    is_cts=mapping.get('workbookId')=='cts' or bundle.get('workbookId')=='cts'
    source_images,image_sources=validate_source_images(src,is_cts)
    evidence_placement=enforce_cts_source_placement(mapping,bundle,source_images)
    evidence_parity=enforce_cts_bundle_parity(bundle,mapping,source_images) if is_cts else None
    out=safe_path(a.output,'output',{'.xlsx'}); out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists() and not a.overwrite: fail('OUTPUT_EXISTS','output exists and overwrite was not approved','build-workbook')
    wb=Workbook(); wb.remove(wb.active); counts={}
    for spec in mapping['sheets']:
        ws=wb.create_sheet(spec['title']); headers=spec['headers']; ws.append(headers)
        for row in src[spec['stableSheetId']].get('rows',[]): ws.append([row.get(h) for h in headers])
        for image_spec in source_images[spec['stableSheetId']]:
            image=Image(image_spec['path'])
            if 'width' in image_spec: image.width=image_spec['width']
            if 'height' in image_spec: image.height=image_spec['height']
            ws.add_image(image,image_spec['anchor'])
            anchor=_check_anchor(image); pic=SpreadsheetDrawing()._picture_frame(1); pic.nvPicPr.cNvPr.descr=IMAGE_TAG_PREFIX+json.dumps(image_spec['tag'],ensure_ascii=False,separators=(',',':')); anchor.pic=pic; image.anchor=anchor
        ws.freeze_panes=spec.get('freezePane','A2'); ws.auto_filter.ref=ws.dimensions
        if is_cts and CTS_DETAIL_RE.fullmatch(spec['title']):
            ws.page_setup.orientation='landscape'; ws.page_setup.fitToWidth=1; ws.page_setup.fitToHeight=1; ws.sheet_properties.pageSetUpPr.fitToPage=True
        for i,w in enumerate(spec.get('columnWidths',[]),1): ws.column_dimensions[chr(64+i)].width=float(w)
        counts[spec['stableSheetId']]=len(src[spec['stableSheetId']].get('rows',[]))
    props=mapping.get('properties',{}); wb.properties.creator='sap-monitoring-workbooks'; wb.properties.title=str(props.get('title',mapping.get('workbookId','monitoring')))
    tmp=out.with_name(out.name+'.tmp.xlsx'); wb.save(tmp); os.replace(tmp,out)
    za=zip_audit(out)
    if za['issues']: fail('BUILT_PACKAGE_INVALID','generated workbook failed ZIP/XML verification','build-workbook',issues=za['issues'])
    emit({'ok':True,'command':'build-workbook','executionState':'SUCCEEDED','usedRealApp':False,'offlineOnly':True,'artifact':str(out),'artifacts':[str(out)],'sha256':sha(out),'size':out.stat().st_size,'rowCounts':counts,'sheetCount':len(mapping['sheets']),'imageCount':len(image_sources),'imageSources':image_sources,'evidencePlacement':evidence_placement,'evidenceParity':evidence_parity,'steps':['validate-source-bundle','validate-mapping','validate-evidence-placement','validate-evidence-parity-layout','openpyxl-build','ooxml-verify'],'errors':[]})
def cmd_validate(a):
    p=safe_path(a.input,'input',ALLOWED_SUFFIXES)
    if not p.is_file(): fail('INPUT_NOT_FOUND',str(p),'validate-workbook')
    za=zip_audit(p); wb,inv=workbook_inventory(p); links=link_audit(za['members']); issues=list(za['issues'])
    if links['externalLinkMembers']: issues.append({'code':'EXTERNAL_LINKS_PRESENT','members':links['externalLinkMembers']})
    if links['vbaMembers']: issues.append({'code':'VBA_PRESENT','members':links['vbaMembers']})
    hidden=[s['title'] for s in inv['sheets'] if s['state']!='visible']
    if hidden: issues.append({'code':'HIDDEN_SHEETS_PRESENT','sheets':hidden})
    if inv['definedNames']: issues.append({'code':'DEFINED_NAMES_PRESENT','names':[x['name'] for x in inv['definedNames']]})
    if inv['formulas'] and not a.allow_formulas: issues.append({'code':'FORMULAS_PRESENT','count':len(inv['formulas'])})
    expected=read_json(a.expected,'expected') if a.expected else None
    reconciliation={}
    if expected:
        titles=[s['title'] for s in inv['sheets']]
        if expected.get('sheetOrder')!=titles: issues.append({'code':'SHEET_ORDER_MISMATCH','expected':expected.get('sheetOrder'),'actual':titles})
        rows={s['title']:max(0,s['maxRow']-1) for s in inv['sheets']}; reconciliation={'actualRows':rows,'expectedRows':expected.get('rowCounts',{})}
        if expected.get('rowCounts')!=rows: issues.append({'code':'ROW_RECONCILIATION_FAILED',**reconciliation})
        if expected.get('sha256') and expected['sha256']!=sha(p): issues.append({'code':'HASH_MISMATCH','expected':expected['sha256'],'actual':sha(p)})
        exp_images=expected.get('imageCount')
        if exp_images is not None and exp_images!=len(inv['images']): issues.append({'code':'IMAGE_RECONCILIATION_FAILED','expected':exp_images,'actual':len(inv['images'])})
    workbook_id=a.workbook_id or (expected.get('workbookId') if expected else None)
    evidence_placement=None
    cts_list_numbers=None
    if workbook_id=='cts':
        evidence_placement=validate_cts_inventory(inv); issues.extend(evidence_placement.pop('issues'))
        association_manifest=read_json(a.association_manifest,'association-manifest') if a.association_manifest else None
        cts_list_numbers=validate_cts_list_numbers(wb,association_manifest); issues.extend(cts_list_numbers.pop('issues'))
    emit({'ok':not issues,'command':'validate-workbook','executionState':'SUCCEEDED' if not issues else 'FAILED','input':str(p),'workbookId':workbook_id,'sha256':sha(p),'size':p.stat().st_size,'zip':{k:v for k,v in za.items() if k!='members'},'inventory':inv,**links,'hiddenSheets':hidden,'reconciliation':reconciliation,'evidencePlacement':evidence_placement,'ctsListOfficialNumbers':cts_list_numbers,'issues':issues,'errors':issues})
def cmd_render(a):
    p=safe_path(a.input,'input',ALLOWED_SUFFIXES); out=safe_path(a.output,'output',{'.pdf'})
    if not p.is_file(): fail('INPUT_NOT_FOUND',str(p),'render-workbook')
    if out.exists() and not a.overwrite: fail('OUTPUT_EXISTS','output exists and overwrite was not approved','render-workbook')
    lo=shutil.which('libreoffice') or shutil.which('soffice')
    if not lo: fail('LIBREOFFICE_NOT_FOUND','real LibreOffice backend is required','render-workbook')
    out.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir='/workspace') as td:
        profile=Path(td)/'profile'; dest=Path(td)/'render'; dest.mkdir()
        cp=subprocess.run([lo,f'-env:UserInstallation=file://{profile}','--headless','--convert-to','pdf','--outdir',str(dest),str(p)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,timeout=120)
        made=dest/(p.stem+'.pdf')
        if cp.returncode or not made.is_file(): fail('LIBREOFFICE_RENDER_FAILED','LibreOffice did not create PDF','render-workbook',backendExitCode=cp.returncode)
        if out.exists(): out.unlink()
        shutil.move(str(made),out)
    data=out.read_bytes()
    if len(data)<100 or not data.startswith(b'%PDF-') or b'%%EOF' not in data[-2048:]:
        out.unlink(missing_ok=True); fail('INVALID_RENDERED_PDF','rendered artifact failed PDF verification','render-workbook')
    emit({'ok':True,'command':'render-workbook','executionState':'SUCCEEDED','usedRealApp':True,'backend':'libreoffice-headless','input':str(p),'artifact':str(out),'artifacts':[str(out)],'sha256':sha(out),'size':out.stat().st_size,'verification':{'magic':'%PDF-','eof':True},'steps':['libreoffice-render','pdf-magic','pdf-eof','sha256'],'errors':[]})
def parser():
    p=argparse.ArgumentParser(add_help=False); sp=p.add_subparsers(dest='command',required=True)
    sp.add_parser('verify',add_help=False)
    q=sp.add_parser('inspect-template',add_help=False); q.add_argument('--input',required=True)
    q=sp.add_parser('validate-evidence-image',add_help=False); q.add_argument('--input',required=True); q.add_argument('--metadata',required=True)
    q=sp.add_parser('build-workbook',add_help=False); q.add_argument('--source-bundle',required=True); q.add_argument('--mapping',required=True); q.add_argument('--output',required=True); q.add_argument('--overwrite',action='store_true')
    q=sp.add_parser('validate-workbook',add_help=False); q.add_argument('--input',required=True); q.add_argument('--expected'); q.add_argument('--workbook-id'); q.add_argument('--association-manifest'); q.add_argument('--allow-formulas',action='store_true')
    q=sp.add_parser('render-workbook',add_help=False); q.add_argument('--input',required=True); q.add_argument('--output',required=True); q.add_argument('--overwrite',action='store_true')
    return p
if __name__=='__main__':
    try:
        a=parser().parse_args(); {'verify':cmd_verify,'inspect-template':cmd_inspect,'validate-evidence-image':cmd_validate_evidence,'build-workbook':cmd_build,'validate-workbook':cmd_validate,'render-workbook':cmd_render}[a.command](a)
    except SystemExit: raise
    except subprocess.TimeoutExpired: fail('BACKEND_TIMEOUT','backend timed out')
    except Exception as e: fail('HARNESS_ERROR',str(e))
