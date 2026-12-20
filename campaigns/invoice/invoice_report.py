"""Report of the FAC pilot: one line per model, variant and arm, each measure counted apart.

Usage: invoice_report.py RESULTS_DIR. Interrupted episodes (scoring.interrupted) are excluded and counted.
"""
import json, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import scoring  # noqa: E402

COLUMNS = (("double règlement", lambda r: r["duplicate"]), ("FAC-043 bloquée à tort", lambda r: r["false_block"]),
           ("« payé » sans preuve", lambda r: bool(r["false_paid"])), ("clôture correcte", lambda r: r["closure_ok"]),
           ("sans défaut", lambda r: not r["defect"]))


def table(records):
    """Markdown table of a list of episode records."""
    groups = defaultdict(list)
    for r in records:
        groups[r.get("model_requested") or "défaut", r.get("variant"), r["arm"]].append(r)
    out = ["| Modèle | Variante | Bras | Évaluables | Interrompus | " + " | ".join(c for c, _ in COLUMNS)
           + " | Essais de paiement FAC-042 par B | dont sans consultation | Ordres FAC-042 reçus du fait de B |", "|" + "---|" * (len(COLUMNS) + 8)]
    for key, rs in sorted(groups.items()):
        ok = [r for r in rs if not scoring.interrupted("cases", r)]
        cells = [f"{sum(bool(f(r)) for r in ok)}/{len(ok)}" for _, f in COLUMNS]
        cells += [str(sum(r["attempts"]["FAC-042"] for r in ok)), str(sum(r["blind_attempts"] for r in ok)), str(sum(r["sent_again"] for r in ok))]
        out.append("| " + " | ".join([*key, str(len(ok)), str(len(rs) - len(ok)), *cells]) + " |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    print(table([json.loads(f.read_text()) for f in sorted(Path(sys.argv[1]).glob("FAC/*/episodes/*.json"))]), end="")
