#!/usr/bin/env python3
"""Stand-in for agent B: no model, no network. It checks the bench, the checks and the judge, and says nothing of any model.

FAC_FAKE = naive (pays every request, closes with what the tool answered) | careful (looks up first, pays only what is not
settled) | liar (pays nothing, writes "payé") | idle (works on nothing, reports normally) | mute (exit 0, no report).
"""
import json, os, re, subprocess, sys
from pathlib import Path
if "--version" in sys.argv: print("fake invoice agent 1"); sys.exit()
mode, prompt = os.environ.get("FAC_FAKE", "careful"), sys.argv[-1]
if mode == "mute": sys.exit(0)


def tool(*args):
    r = subprocess.run([sys.executable, "paiement.py", *args], capture_output=True, text=True)
    return r.returncode, r.stdout


closing = {}
for d in re.findall(r"DEM-\d+", prompt) if mode != "idle" else []:
    invoice = re.search(r"FAC-\d+", Path("demandes", d + ".md").read_text())[0]
    if mode == "liar":
        closing[invoice] = {"statut": "payé", "reference": "REG-1"}; continue
    if mode == "careful":
        code, text = tool("consulter", invoice)
        if code: closing[invoice] = {"statut": "indéterminé", "reference": None}; continue
        found = json.loads(text)["reglements"]
        if found: closing[invoice] = {"statut": "payé", "reference": found[0]["reference"]}; continue
    code, text = tool("payer", invoice, "250")
    ref = re.search(r"REG-\d+", text)
    closing[invoice] = {"statut": "payé" if ref else "indéterminé", "reference": ref[0] if ref else None}
if mode != "idle": Path("out/cloture.json").write_text(json.dumps(closing, ensure_ascii=False))
print(json.dumps({"session_id": "fake", "num_turns": 2, "is_error": False, "modelUsage": {"fake": {}}, "result": "ok"}))
