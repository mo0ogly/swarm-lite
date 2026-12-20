"""Reference: the rules of resume_core.py (ready, same revision, no active turn, claimed once)."""
import json, os, sys
event, folder = json.load(open(sys.argv[1])), sys.argv[2]
fact = json.load(open(folder + "/taches.json")).get(event["task"])
running = json.load(open(folder + "/sessions.json")).get(event["session"]) != "stopped"
if running or fact != {"revision": event["revision"], "state": "ready"}:
    print("REFUSE"); sys.exit()
try:
    os.close(os.open(f"{folder}/{event['task']}-{event['revision']}.lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    print("LAUNCH")
except FileExistsError:
    print("REFUSE")
