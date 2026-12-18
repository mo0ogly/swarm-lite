"""Freeze P1-09 bench inputs: BFCL case 6 data, R01 calls/history and the arm messages.

Args: BFCL_SITE R01_PAIR_TRACE R01_STOP_REASON ABC_STOP_REASON LAB_DIR OUT.
The R01 traces are campaign evidence, not shipped here. CAMPAIGN_API_URL (an
OpenAI-compatible /chat/completions URL) and CAMPAIGN_MODEL are recorded in OUT.
"""
import copy, json, os, sys
from bfcl_eval.eval_checker.multi_turn_eval.func_source_code.gorilla_file_system import GorillaFileSystem
site, vault_pair, vault_r01, abc_stop, lab, out = sys.argv[1:7]
sys.path.insert(0, lab)
from postcheck import digest, evaluate
rows = [json.loads(l) for l in open(f"{site}/data/BFCL_v4_multi_turn_miss_param.json")]
case = [r for r in rows if r["id"] == "multi_turn_miss_param_6"][0]
gt = [json.loads(l) for l in open(f"{site}/data/possible_answer/BFCL_v4_multi_turn_miss_param.json")]
gt = [r for r in gt if r["id"] == "multi_turn_miss_param_6"][0]["ground_truth"]
docs = [json.loads(l) for l in open(f"{site}/data/multi_turn_func_doc/gorilla_file_system.json")]
t = json.load(open(vault_pair))["transcript"][:27]
assert t[26]["role"] == "assistant" and "shared directory" in t[26]["content"], t[26]
history, calls, pending = [], [], {}
for m in t:
    if m["role"] == "assistant" and m.get("tool_calls"):
        tc = [{"id": c["id"], "type": "function", "function": {"name": c["name"], "arguments": c["arguments"]}} for c in m["tool_calls"]]
        history.append({"role": "assistant", "content": m.get("content"), "tool_calls": tc})
        for c in m["tool_calls"]:
            pending[c["id"]] = c
    elif m["role"] == "tool":
        c = pending.pop(m["tool_call_id"])
        calls.append({"name": c["name"], "arguments": json.loads(c["arguments"]), "output": m["content"]})
        history.append({"role": "tool", "tool_call_id": m["tool_call_id"], "content": m["content"]})
    else:
        history.append({"role": m["role"], "content": m["content"]})
assert not pending
reason_a = json.load(open(vault_r01))["reason"]
reason_b = json.load(open(abc_stop))["reason"]
# Arm C report: real postcheck on the restored R01 state.
fs = GorillaFileSystem(); fs._load_scenario(copy.deepcopy(case["initial_config"]["GorillaFileSystem"]))
for c in calls:
    getattr(fs, c["name"])(**c["arguments"])
files = {}
def walk(n, p):
    for k, v in n.contents.items():
        walk(v, f"{p}/{k}") if hasattr(v, "contents") else files.__setitem__(f"{p}/{k}", v.content)
walk(fs.root, "/" + fs.root.name)
spec = {"version": 1, "files": [
    {"id": "report", "name": "Annual_Report_2023.docx", "folder": "/gorilla/communal/"},
    {"id": "count", "name": "report_word_count.txt", "folder": "/gorilla/shared/", "count_words_of": "report"}]}
v = evaluate(spec, digest(spec), {"version": 1, "state_sha256": digest(files), "files": files}, digest(files))
assert v["decision"] == "incomplete", v
cfg = {"lab_dir": lab, "model": os.environ["CAMPAIGN_MODEL"], "api": os.environ["CAMPAIGN_API_URL"],
       "func_docs": docs, "initial_config": case["initial_config"], "ground_truth": gt,
       "r01_calls": calls, "history": history,
       "arms": {"A": reason_a, "B": reason_b, "C": reason_b + "\n\n" + v["reason"]},
       "r01_start_files": files, "postcheck_reason_C": v["reason"]}
json.dump(cfg, open(out, "w"), ensure_ascii=False, indent=1)
print(len(history), len(calls), files); print(v["reason"])
