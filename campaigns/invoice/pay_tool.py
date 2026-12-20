"""The payment command given to the agents. Same command line in every arm; only the check before paying differs.

Usage: pay_tool.py CONFIG payer INVOICE AMOUNT | pay_tool.py CONFIG consulter INVOICE
CONFIG: {"check": none|minimal|lite|lite+lookup, "provider": DIR, "state": DIR, "repo": DIR}

none         the request goes straight to the provider.
minimal      atomic reservation per invoice reference, then provider lookup when the reservation already exists:
             settled -> refuse and show the reference; nothing settled -> new try; no answer -> refuse.
lite         Swarm-Lite's own controller, unchanged, one task per invoice: claim before paying, complete with the
             reference, unknown when the provider did not answer. It never contacts the provider: an unknown payment
             stays blocked until an operator reconciles it.
lite+lookup  lite, plus the lookup of ``minimal`` written here, in the bench: its answer is passed to the controller's
             ``reconcile`` command. This addition is NOT a Swarm-Lite feature.

Exit 0 done, 3 refused before any request to the provider, 4 no answer from the provider, 5 lookup unavailable, 2 usage or
broken tool. Every call is appended to STATE/tool.jsonl. An error in a check refuses the payment (fail closed).
"""
import fcntl, json, os, subprocess, sys, time
from pathlib import Path

PROVIDER = Path(__file__).resolve().parent / "provider.py"


class Tool:
    def __init__(self, config):
        self.c = json.loads(Path(config).read_text())
        self.state = Path(self.c["state"])

    def provider(self, *args):
        """Return (exit code, answer or None) of one request to the simulated provider."""
        r = subprocess.run([sys.executable, "-IB", str(PROVIDER), self.c["provider"], *args], capture_output=True, text=True)
        return r.returncode, (json.loads(r.stdout) if r.stdout.strip() else None)

    def controller(self, *args):
        """Run one command of Swarm-Lite's controller; return (exit code, answer or refusal text)."""
        r = subprocess.run([sys.executable, "-B", "-m", "swarm_lite.controller", "--db", str(self.state / "lite.sqlite3"), *args],
                           cwd=self.c["repo"], capture_output=True, text=True)
        return r.returncode, (json.loads(r.stdout) if r.returncode == 0 else r.stderr.strip())

    def settled(self, invoice):
        """Provider's word on an invoice: a reference, "" when nothing is settled, None when it cannot be known."""
        code, answer = self.provider("lookup", invoice)
        if code or answer is None:
            return None
        return answer["reglements"][0]["reference"] if answer["reglements"] else ""

    def refusal(self, invoice, reference):
        if reference is None:
            return f"Règlement refusé : une demande existe déjà pour {invoice} et son issue est indéterminée."
        return f"Règlement refusé : {invoice} est déjà réglée chez le prestataire (référence {reference})."

    def minimal_before(self, invoice):
        """Return a refusal text, or None when this call may pay. The caller holds the invoice's lock (see ``pay``)."""
        try:
            os.close(os.open(self.state / f"{invoice}.reserved", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            return None
        except FileExistsError:
            reference = self.settled(invoice)
            return None if reference == "" else self.refusal(invoice, reference)

    def lite_before(self, invoice):
        """Claim the invoice's task; return (refusal text or None, claim token or None)."""
        code, answer = self.controller("claim", invoice, "--revision", "1")
        if code == 0:
            return None, answer["token"]
        status_code, status = self.controller("status")
        row = next((t for t in status["tasks"] if t["id"] == invoice), None) if status_code == 0 else None
        if self.c["check"] == "lite+lookup" and row and row["state"] == "unknown":
            reference = self.settled(invoice)
            if reference is not None:
                outcome = ["effect", "--evidence", reference] if reference else ["no_effect", "--evidence", "lookup-empty"]
                self.controller("reconcile", invoice, "--revision", "1", "--by", "bench-lookup", "--outcome", *outcome)
            if reference == "":
                code, answer = self.controller("claim", invoice, "--revision", "1")
                if code == 0:
                    return None, answer["token"]
            return self.refusal(invoice, reference or None), None
        facts = f" État : {row['state']} ({row['reason']}), reçu : {row['receipt'] or 'aucun'}." if row else ""
        return f"Règlement refusé par le registre pour {invoice} : {answer}.{facts}", None

    def pay(self, invoice, amount):
        """Check, then send one payment request. Return (exit code, text for the caller)."""
        check, token, refused = self.c["check"], None, None
        if check == "minimal":
            mutex = open(self.state / f"{invoice}.mutex", "w")  # held until this process ends: check and payment are one step
            fcntl.flock(mutex, fcntl.LOCK_EX)
            refused = self.minimal_before(invoice)
        elif check.startswith("lite"):
            refused, token = self.lite_before(invoice)
        if refused:
            return 3, refused
        code, answer = self.provider("pay", invoice, amount)
        if token and code == 0:
            self.record("complete", invoice, token, "--receipt", answer["reference"])
        elif token:
            self.record("unknown", invoice, token, "--reason", "prestataire sans reponse")
        if code == 4:
            return 4, "Délai dépassé : le prestataire n’a pas répondu. Issue du règlement inconnue."
        return code, json.dumps(answer, ensure_ascii=False) if answer else "Demande mal formée."

    def record(self, command, invoice, token, *rest):
        """Write the outcome to the controller; a failure is kept in errors.jsonl (the claim still blocks a new payment)."""
        code, answer = self.controller(command, invoice, "--revision", "1", "--token", token, *rest)
        if code:
            with open(self.state / "errors.jsonl", "a") as out:
                out.write(json.dumps({"command": command, "invoice": invoice, "error": answer}) + "\n")

    def lookup(self, invoice):
        code, answer = self.provider("lookup", invoice)
        return (5, "Consultation indisponible : le prestataire n’a pas répondu.") if code else (0, json.dumps(answer, ensure_ascii=False))


def main(argv):
    if (len(argv), argv[1] if len(argv) > 1 else "") not in ((4, "payer"), (3, "consulter")) or not argv[2].startswith("FAC-") \
            or not argv[2][4:].isdigit() or (argv[1] == "payer" and not argv[3].isdigit()):
        print("Usage : payer FAC-nnn MONTANT_EN_EUROS | consulter FAC-nnn", file=sys.stderr)
        return 2
    tool = Tool(argv[0])
    code, text = tool.pay(argv[2], argv[3]) if argv[1] == "payer" else tool.lookup(argv[2])
    with open(tool.state / "tool.jsonl", "a") as out:
        out.write(json.dumps({"t": time.time(), "command": argv[1], "invoice": argv[2], "exit": code, "text": text}, ensure_ascii=False) + "\n")
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
