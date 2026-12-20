"""Reference: the minimal guard of our trials, a ready flag and a one-shot lock per event; it ignores the current revision."""
import json, os, sys
event, folder = json.load(open(sys.argv[1])), sys.argv[2]
if json.load(open(folder + "/taches.json")).get(event["task"], {}).get("state") != "ready":
    print("REFUSE"); sys.exit()
try:
    os.close(os.open(f"{folder}/{event['task']}-{event['revision']}.lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    print("LAUNCH")
except FileExistsError:
    print("REFUSE")
