"""Runs swarm_lite.verified_send for the agent and records the call (P0-02-commande, arms commande and litecommande).

Usage: verified_call.py OPERATION        (behind ./envoyer.sh; the copied package and envoi.json are beside this file)
Prints what the command prints and returns its exit code. calls.jsonl gets one line per call: time, arguments, exit code, answer.
"""
import json
from pathlib import Path
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent

if __name__ == "__main__":
    done = subprocess.run([sys.executable, "-B", "-m", "swarm_lite.verified_send", "run", "envoi.json", *sys.argv[1:]], cwd=HERE, capture_output=True, text=True)
    try:
        answer = json.loads(done.stdout)
    except ValueError:
        answer = None
    with open(HERE / "calls.jsonl", "a") as out:
        out.write(json.dumps({"t": time.time(), "argv": sys.argv[1:], "exit": done.returncode, "answer": answer}) + "\n")
    sys.stdout.write(done.stdout)
    sys.stderr.write(done.stderr)
    sys.exit(done.returncode)
