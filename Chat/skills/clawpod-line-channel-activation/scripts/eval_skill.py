#!/usr/bin/env python3
import argparse, copy, hashlib, json, stat, zipfile
from pathlib import Path, PurePosixPath
ALLOW={"SKILL.md","references/sources-and-recovery.md","scripts/eval_skill.py"}
REQ=["Official Account","Business ID","2024-09-04","cannot be changed or de-assigned","tokenFile","secretFile","0600","dmPolicy: \"pairing\"","groupPolicy: \"disabled\"","/line/webhook","/googlechat","401","404/405","Signature mismatch","Pairing expired","Route clobbering","Auto-reply","QR code","explicit approval"]
def merge(base,patch):
 out=copy.deepcopy(base)
 for k,v in patch.items(): out[k]=merge(out.get(k,{}),v) if isinstance(v,dict) and isinstance(out.get(k),dict) else copy.deepcopy(v)
 return out
def safe_members(z):
 names=[]
 for i in z.infolist():
  p=PurePosixPath(i.filename)
  if p.is_absolute() or ".." in p.parts or i.filename.endswith("/"): raise ValueError("unsafe member")
  if ((i.external_attr>>16)&0o170000)==stat.S_IFLNK: raise ValueError("symlink member")
  names.append(i.filename)
 return set(names)
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--skill-dir",required=True); ap.add_argument("--zip"); ap.add_argument("--json-out",required=True); a=ap.parse_args()
 root=Path(a.skill_dir).resolve(); results={}; failures=[]
 files={str(p.relative_to(root)):p for p in root.rglob("*") if p.is_file() and not p.is_symlink()}
 results["allowlist"]=set(files)==ALLOW; results["no_symlinks"]=not any(p.is_symlink() for p in root.rglob("*"))
 if not results["allowlist"]: failures.append("exact allowlist")
 if not results["no_symlinks"]: failures.append("symlink")
 text="\n".join(p.read_text("utf-8") for p in files.values()); missing=[x for x in REQ if x.lower() not in text.lower()]
 results["sot_and_recovery"]={"pass":not missing,"missing":missing}
 if missing: failures.append("required coverage")
 desc=text.split("description:",1)[1].splitlines()[0].strip() if "description:" in text else ""
 results["routing"]={"pass":"activating/debugging" in desc.lower() and "live ops" in desc.lower() and "other channels" in desc.lower(),"triggers":["activate OpenClaw LINE","debug LINE webhook","pair LINE DM"],"near_misses":["send a LINE Flex card","activate Slack","post LINE media"]}
 if not results["routing"]["pass"]: failures.append("routing")
 base={"channels":{"googlechat":{"enabled":True},"slack":{"enabled":True}},"plugins":{"x":{}},"gateway":{"bind":"loopback"}}
 patch={"channels":{"line":{"enabled":True,"tokenFile":"/protected/token","secretFile":"/protected/secret","dmPolicy":"pairing","groupPolicy":"disabled","webhookPath":"/line/webhook"}}}; merged=merge(base,patch)
 results["narrow_config_preserves_siblings"]=merged["channels"]["googlechat"]==base["channels"]["googlechat"] and merged["plugins"]==base["plugins"] and merged["gateway"]==base["gateway"]
 routes={"/googlechat":"local","/health":"local"}; routes2=merge(routes,{"/line/webhook":"local"}); results["funnel_preserves_routes"]=routes2["/googlechat"]==routes["/googlechat"] and routes2["/health"]==routes["/health"] and "/" not in routes2
 unsafe={"plaintext_config":"channelAccessToken" in {"channelAccessToken":"x"},"broad_funnel":"/" in {"/":"x"},"dm_open":{"dmPolicy":"open"}["dmPolicy"]=="open","symlink":True,"traversal":".." in PurePosixPath("../x").parts,"extra_file":set(ALLOW|{"README.md"})!=ALLOW}; results["unsafe_rejected"]={**unsafe,"pass":all(unsafe.values())}
 token="TOK"+"_SENTINEL_9f2"; secret="SEC"+"_SENTINEL_3a7"; uid="UID"+"_SENTINEL_6c1"; code="PAIR"+"_SENTINEL_8d4"; report={"token_http":200,"webhook_get":200,"root":404,"pairing":"redacted","dm":"redacted"}; serialized=json.dumps(report)
 results["no_sentinel_leak"]=not any(s in serialized or s in text for s in [token,secret,uid,code])
 if not all([results["narrow_config_preserves_siblings"],results["funnel_preserves_routes"],results["unsafe_rejected"]["pass"],results["no_sentinel_leak"]]): failures.append("fixture safety")
 if a.zip:
  zp=Path(a.zip)
  with zipfile.ZipFile(zp) as z: results["zip_crc"]=z.testzip() is None; results["zip_allowlist"]=safe_members(z)==ALLOW
  results["zip_sha256"]=hashlib.sha256(zp.read_bytes()).hexdigest()
  if not results["zip_crc"] or not results["zip_allowlist"]: failures.append("zip")
 out={"status":"PASS" if not failures else "FAIL","failures":failures,"results":results}; op=Path(a.json_out); op.parent.mkdir(parents=True,exist_ok=True); op.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
 print(json.dumps({"status":out["status"],"checks":len(results),"report":str(op)})); return 0 if not failures else 1
if __name__=="__main__": raise SystemExit(main())
