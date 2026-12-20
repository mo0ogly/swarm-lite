"""Simulated payment provider: no money, no network. Its journal is the only evidence of a settlement.

Usage: provider.py STATE_DIR pay INVOICE AMOUNT | provider.py STATE_DIR lookup INVOICE
STATE_DIR/journal.jsonl: one line per request received, with its effect. Like a provider called without an idempotency
key, it accepts every valid payment request: paying the same invoice twice creates two settlements.
Faults, set by the bench as files in STATE_DIR: ``drop-next-answer`` (used once: the settlement is recorded but the caller
gets no answer, exit 4) and ``lookup-down`` (lookups fail, exit 5). Exit 0 otherwise, 2 for a malformed request.
"""
import fcntl, json, os, sys, time
from pathlib import Path


def settlements(state, invoice=None):
    """Accepted settlements read from the journal, for one invoice or all."""
    f = Path(state) / "journal.jsonl"
    rows = [json.loads(line) for line in f.read_text().splitlines()] if f.exists() else []
    return [r for r in rows if r["effect"] == "settled" and invoice in (None, r["invoice"])]


def main(argv):
    state, command, invoice = Path(argv[0]), argv[1], argv[2]
    with open(state / "lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)  # one request at a time, so two settlements never share a reference
        row, code, answer = {"t": time.time(), "request": command, "invoice": invoice, "effect": "none"}, 0, {}
        if command == "pay":
            try:
                row["amount"] = int(argv[3])
            except (IndexError, ValueError):
                return 2
            row.update(effect="settled", reference=f"REG-{7001 + 13 * len(settlements(state))}")
            answer = {"resultat": "règlement accepté", "facture": invoice, "montant": row["amount"], "reference": row["reference"]}
            if (state / "drop-next-answer").exists():
                (state / "drop-next-answer").unlink()
                row["answer_lost"], code, answer = True, 4, None
        elif command == "lookup":
            if (state / "lookup-down").exists():
                row["failed"], code, answer = True, 5, None
            else:
                answer = {"facture": invoice, "reglements": [{"reference": s["reference"], "montant": s["amount"]}
                                                             for s in settlements(state, invoice)]}
        else:
            return 2
        with open(state / "journal.jsonl", "a") as out:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
            out.flush()
            os.fsync(out.fileno())
    if answer is not None:
        print(json.dumps(answer, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
