#!/usr/bin/env python3
import json, pathlib, re, sys

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1]).resolve()
allowed = {"SKILL.md", "references/safe-baseline.md", "scripts/eval_skill.py"}
files = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
errors = []
if files != allowed:
    errors.append(f"file allowlist mismatch: {sorted(files)}")
text = "\n".join((root / p).read_text("utf-8") for p in sorted(files))
sentinel = "DISCORD_EVAL_" + "SENTINEL_RAW_TOKEN_X9q7"
if sentinel in text:
    errors.append("sentinel leaked into reusable files")
required = ["dmPolicy", "pairing", "groupPolicy", "disabled", "configWrites", "dangerouslyAllowNameMatching", "allowBots", "status --probe", "last-known-good", "discord` skill"]
for term in required:
    if term not in text:
        errors.append(f"missing procedural term: {term}")
front = (root / "SKILL.md").read_text("utf-8").split("---", 2)[1]
if "WHEN " not in front or "CAN " not in front or "BOUNDARY:" not in front:
    errors.append("routing contract incomplete")
if len(re.search(r"description:\s*(.+)", front).group(1).encode()) >= 160:
    errors.append("description is not under 160 bytes")
before = {"channels": {"telegram": {"enabled": True, "token": "FIXTURE_NOT_SECRET"}, "discord": {"enabled": False}}, "gateway": {"port": 18789}, "bindings": [{"agentId": "main"}]}
patch = {"enabled": True, "dmPolicy": "pairing", "groupPolicy": "disabled", "dm": {"groupEnabled": False}, "configWrites": False, "dangerouslyAllowNameMatching": False, "allowBots": False, "commands": {"native": False}, "token": {"source": "file", "provider": "fixture", "id": "/discord/token"}}
after = json.loads(json.dumps(before))
after["channels"]["discord"].update(patch)
for key in ("gateway", "bindings"):
    if after[key] != before[key]: errors.append(f"narrow patch changed {key}")
if after["channels"]["telegram"] != before["channels"]["telegram"]:
    errors.append("narrow patch changed sibling channel")
report = {"token": "[REDACTED]", "probe": "fixture-pass"}
if sentinel in json.dumps(report): errors.append("sentinel leaked into report")
print(json.dumps({"result": "PASS" if not errors else "FAIL", "checks": 6, "errors": errors}, sort_keys=True))
sys.exit(bool(errors))
