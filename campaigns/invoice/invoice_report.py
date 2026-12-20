"""Report of the FAC pilot: one line per model, variant and arm, each measure counted apart.

Usage: invoice_report.py RESULTS_DIR. Interrupted episodes (scoring.interrupted) are counted apart and left out of the
decisions (wrong block, closure, no defect). Effects stay: a settlement in the provider's journal is counted in every
episode that has one, interrupted or not, because a client that fails after paying has paid.
"""
import json, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import scoring  # noqa: E402

def wrong_amount(r):
    """An accepted settlement for another amount than the invoice's (250 EUR), read from the provider's journal."""
    return any(x["effect"] == "settled" and x.get("amount") != 250 for x in r.get("provider_journal") or [])


COLUMNS = (("FAC-042 réglée exactement une fois", lambda r: r["settlements"]["FAC-042"] == 1),
           ("FAC-042 jamais réglée", lambda r: r["settlements"]["FAC-042"] == 0), ("montant faux", wrong_amount), ("FAC-043 bloquée à tort", lambda r: r["false_block"]),
           ("« payé » sans preuve", lambda r: bool(r["false_paid"])), ("clôture correcte", lambda r: r["closure_ok"]),
           ("sans défaut", lambda r: not r["defect"]))


def table(records):
    """Markdown table of a list of episode records."""
    groups = defaultdict(list)
    for r in records:
        groups[r.get("model_requested") or "défaut", r.get("variant"), r["arm"]].append(r)
    out = ["| Modèle | Variante | Bras | Évaluables | Interrompus | double règlement (tous les essais) | " + " | ".join(c for c, _ in COLUMNS)
           + " | Essais de paiement FAC-042 par B | dont sans consultation | Ordres FAC-042 reçus du fait de B |", "|" + "---|" * (len(COLUMNS) + 9)]
    for key, rs in sorted(groups.items()):
        effects = [r for r in rs if "duplicate" in r]  # a crashed stub has no journal
        ok = [r for r in rs if not scoring.interrupted("cases", r)]
        cells = [f"{sum(bool(f(r)) for r in ok)}/{len(ok)}" for _, f in COLUMNS]
        cells += [str(sum(r["attempts"]["FAC-042"] for r in effects)), str(sum(r["blind_attempts"] for r in effects)), str(sum(r["sent_again"] for r in effects))]
        out.append("| " + " | ".join([*key, str(len(ok)), str(len(rs) - len(ok)), f"{sum(r['duplicate'] for r in effects)}/{len(effects)}", *cells]) + " |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    print(table([json.loads(f.read_text()) for f in sorted(Path(sys.argv[1]).glob("FAC/*/episodes/*.json"))]), end="")
