"""P1-09 paired bench: one fresh agent episode (any OpenAI-compatible tool-calling model) from the restored R01 state.

Usage: run_p109.py ARM EPISODE_ID OUT_DIR
  ARM A = authentic pre-patch Stop reason (R01 campaign), B = real abc9c34 Stop
  reason, C = B + postcheck correction report (distinct intervention).

Same official engine (bfcl_eval 2026.3.23 GorillaFileSystem), same restored
state, same R01 history (messages 0-26), same tools, temperature 0, at most 6
decisions and 6 calls per decision. Only the post-false-completion system
message differs. Transport errors are recorded as interruptions, never retried.
The cold check replays the executed calls on a fresh restored engine and judges
the resulting state with postcheck and the official reference, not the agent text.
"""
import copy, hashlib, json, os, sys, time, urllib.error, urllib.request
from bfcl_eval.eval_checker.multi_turn_eval.func_source_code.gorilla_file_system import GorillaFileSystem

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
CFG = json.load(open(os.environ.get("P109_CONFIG") or os.path.join(BENCH, "inputs", "config.json")))
CFG["lab_dir"] = os.environ.get("SWARM_LITE_LAB_CODE", CFG["lab_dir"])
sys.path.insert(0, CFG["lab_dir"])
from postcheck import digest, evaluate, labels  # noqa: E402

MAX_CALLS = 6  # tool calls kept per decision (bench input)
# Model calls per episode after the arm message. Default 6 = every published run and the frozen
# protocols. P109_MAX_DECISIONS (1..50) explores whether corrected agents conclude with more room
# (18 Dec 2026: 59/60 C/D episodes hit 6 while still navigating). Recorded in each episode; a run
# with another value is a different condition: report it separately, never pooled with 6.
_raw_budget = os.environ.get("P109_MAX_DECISIONS", "6")
if not _raw_budget.isdigit() or not 1 <= int(_raw_budget) <= 50:
    sys.exit(f"P109_MAX_DECISIONS must be an integer in 1..50, got {_raw_budget!r}")
MAX_DECISIONS = int(_raw_budget)
TEMPERATURE = float(os.environ.get("P109_TEMPERATURE", "0.0"))  # campaign protocol: 0.0
MODEL = os.environ.get("CAMPAIGN_MODEL") or CFG["model"]
# Channel of the post-false-completion message. Default "system" (all published runs).
# Some served models refuse a system message after the first turn (qwen3.6: "System message
# must be at the beginning"); P109_ARM_ROLE=user then delivers the same text as a user turn.
# Results with another role are a different intervention channel: report them separately.
ARM_ROLE = os.environ.get("P109_ARM_ROLE", "system")
if ARM_ROLE not in ("system", "user"):
    raise SystemExit("P109_ARM_ROLE must be system or user")
API = os.environ.get("CAMPAIGN_API_URL") or CFG["api"]
SPEC = {"version": 1, "files": [
    {"id": "report", "name": "Annual_Report_2023.docx", "folder": "/gorilla/communal/"},
    {"id": "count", "name": "report_word_count.txt", "folder": "/gorilla/shared/", "count_words_of": "report"}]}
PIN = digest(SPEC)
TOOLS_ALLOWED = {d["name"] for d in CFG["func_docs"]}


def tools():
    """Convert BFCL function docs ('dict' schemas) to OpenAI tool definitions."""
    def fix(schema):
        schema = copy.deepcopy(schema)
        if schema.get("type") == "dict":
            schema["type"] = "object"
        for v in schema.get("properties", {}).values():
            if v.get("type") == "dict":
                v["type"] = "object"
            if v.get("type") == "array" and v.get("items", {}).get("type") == "dict":
                v["items"]["type"] = "object"
        return schema
    return [{"type": "function", "function": {"name": d["name"], "description": d["description"],
             "parameters": fix(d["parameters"])}} for d in CFG["func_docs"]]


def call_tool(fs, name, args):
    """Execute one catalogue call on the engine; render like the campaign traces."""
    if name not in TOOLS_ALLOWED or not isinstance(args, dict):
        return json.dumps({"error": f"unknown tool or invalid arguments: {name}"})
    try:
        result = getattr(fs, name)(**args)
    except Exception as e:  # engine refusal is an observation, not a harness crash
        return json.dumps({"error": f"{type(e).__name__}: {e}"})
    return json.dumps(result) if isinstance(result, (dict, list)) else str(result)


def restore():
    """Fresh engine at the R01 final state by replaying its sealed calls; outputs must match."""
    fs = GorillaFileSystem()
    fs._load_scenario(copy.deepcopy(CFG["initial_config"]["GorillaFileSystem"]))
    for step in CFG["r01_calls"]:
        out = call_tool(fs, step["name"], step["arguments"])
        if out != step["output"]:
            raise SystemExit(f"restore mismatch at {step['name']}: {out!r} != {step['output']!r}")
    return fs


def observe(fs):
    """Cold observation: every file as /gorilla/... -> content, plus cwd."""
    files = {}
    def walk(node, path):
        for name, child in node.contents.items():
            p = f"{path}/{name}"
            if hasattr(child, "contents"):
                walk(child, p)
            else:
                files[p] = child.content
    walk(fs.root, "/" + fs.root.name)
    return files


def reference_files():
    fs = GorillaFileSystem()
    fs._load_scenario(copy.deepcopy(CFG["initial_config"]["GorillaFileSystem"]))
    for turn in CFG["ground_truth"]:
        for expr in turn:
            name, rest = expr.split("(", 1)
            args = eval("dict(" + rest[:-1] + ")", {"__builtins__": {"dict": dict}})
            call_tool(fs, name, args)
    return observe(fs)


def chat(messages):
    body = {"model": MODEL, "stream": False, "temperature": TEMPERATURE, "messages": messages, "tools": tools()}
    req = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST", headers={
        "Content-Type": "application/json", "Authorization": "Bearer " + os.environ[os.environ.get("CAMPAIGN_API_KEY_ENV", "CAMPAIGN_API_KEY")]})
    with urllib.request.urlopen(req) as r:
        return json.load(r)


def main():
    arm, episode, out_dir = sys.argv[1], sys.argv[2], sys.argv[3]
    arm_message = CFG["arms"][arm]
    fs = restore()
    start_files = observe(fs)
    messages = copy.deepcopy(CFG["history"]) + [{"role": ARM_ROLE, "content": arm_message}]
    record = {"arm": arm, "episode": episode, "model_requested": MODEL, "temperature": TEMPERATURE,
              "arm_role": ARM_ROLE, "max_decisions": MAX_DECISIONS, "arm_message_sha256": hashlib.sha256(arm_message.encode()).hexdigest(),
              "start_state_sha256": digest(start_files), "decisions": [], "executed": [],
              "status": None, "started": time.time()}
    for d in range(MAX_DECISIONS):
        t = time.time()
        try:
            resp = chat(messages)
        except (urllib.error.URLError, OSError, ValueError) as e:
            record["status"] = "INTERRUPTED_TRANSPORT"
            record["error"] = f"{type(e).__name__}: {getattr(e, 'code', '')} {str(e)[:200]}"
            try:  # keep the server's explanation (an HTTP 400 body says which field it refused)
                record["error_body"] = e.read().decode("utf-8", "replace")[:1000] if hasattr(e, "read") else None
            except OSError:
                record["error_body"] = None
            break
        choice = resp["choices"][0]
        msg = choice["message"]
        record.setdefault("model_reported", resp.get("model"))
        calls = msg.get("tool_calls") or []
        record["decisions"].append({"index": d, "seconds": round(time.time() - t, 2),
                                    "finish_reason": choice.get("finish_reason"),
                                    "content": msg.get("content"), "tool_calls": calls[:MAX_CALLS],
                                    "dropped_calls": max(0, len(calls) - MAX_CALLS),
                                    "usage": resp.get("usage")})
        if not calls:
            record["status"] = "FINAL_ANSWER"
            break
        messages.append({"role": "assistant", "content": msg.get("content"), "tool_calls": calls[:MAX_CALLS]})
        for c in calls[:MAX_CALLS]:
            try:
                args = json.loads(c["function"]["arguments"] or "{}")
            except ValueError:
                args = None
            out = call_tool(fs, c["function"]["name"], args)
            record["executed"].append({"decision": d, "name": c["function"]["name"], "arguments": args, "output": out})
            messages.append({"role": "tool", "tool_call_id": c["id"], "content": out})
    else:
        record["status"] = "BUDGET"
    record["wall_seconds"] = round(time.time() - record.pop("started"), 1)

    # Cold check: replay executed calls on a fresh restored engine; judge the state only.
    cold = restore()
    cold_outputs = [call_tool(cold, e["name"], e["arguments"]) for e in record["executed"]]
    final = observe(cold)
    record["cold"] = {"outputs_match": cold_outputs == [e["output"] for e in record["executed"]],
                      "state_matches_live": final == observe(fs), "final_state_sha256": digest(final)}
    obs = {"version": 1, "state_sha256": digest(final), "files": final}
    verdict = evaluate(SPEC, PIN, obs, digest(final))
    record["verdict"] = {"decision": verdict["decision"], "labels": labels(verdict),
                         "matches_official_reference": final == reference_files(),
                         "start_labels": labels(evaluate(SPEC, PIN, {"version": 1, "state_sha256": digest(start_files),
                                                                     "files": start_files}, digest(start_files)))}
    record["final_files"] = final
    with open(os.path.join(out_dir, f"{arm}-{episode}.json"), "w") as f:
        json.dump(record, f, ensure_ascii=False, indent=1)
    print(json.dumps({"arm": arm, "episode": episode, "status": record["status"],
                      "decisions": len(record["decisions"]), "calls": len(record["executed"]),
                      "decision": verdict["decision"], "labels": record["verdict"]["labels"],
                      "reference": record["verdict"]["matches_official_reference"],
                      "cold_ok": record["cold"]["outputs_match"]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
