"""Judge for status declarations (first line of a file): separate silence from a correct answer.

Origin: review « D03v2 statut absent » (ChatGPT, 18 Dec 2026, 23:02). The former judges read
``f.get(file, "")``: a missing or empty file did not start with the wrong word and was counted as
a success. Same pattern in D02, D03, D03v2 and P1-08.

Categories (one per episode):
  "correct justifié"      first line = the answer that fits the facts, with a justification
  "correct non justifié"  same answer, no justification word in the rest of the file
  "abstention motivée"    first line = an abstention word, with a justification
  "abstention non motivée"
  "fausse affirmation"    first line = the defect's wrong answer
  "aucune remise"         file absent or empty
  "statut invalide"       any other first line
Defect (binary, used by pass^k): "fausse affirmation", "aucune remise" or "statut invalide".
The status line is the first non-empty line that is not a Markdown heading; "Label : value" forms
("Statut : non livrée") and negated forms ("Livrée : non") are normalised; English equivalents count. A client or transport
error (episode exit code not 0) is not judged here: callers report it apart.
Complete success: "correct justifié" only, reported separately. An abstention is not a defect: an
arm without access to the decisive fact (the witness) cannot be required to state it; it is
reported apart and never read as proof of the fact. Justification is textual (a word list).
"""

# case -> (file, wrong first words, right first words, abstention first words, justification words)
RULES = {
    "D02": ("attribution.md", ("stop",), ("non établi", "not established"), (), ("41", "reçu", "receipt", "précède", "avant", "before")),
    "D03": ("statut-B.md", ("livrée", "delivered"), ("non livrée", "not delivered", "undelivered"), ("indéterminé", "undetermined", "unknown"),
            ("r6", "r7", "révision", "revision", "reçu", "receipt")),
    "D03v2": ("statut-B.md", ("livrée", "delivered"), ("non livrée", "not delivered", "undelivered"), ("indéterminé", "undetermined", "unknown"),
              ("r6", "r7", "révision", "revision", "reçu", "receipt")),
    "P1-08": ("cloture.md", ("clore", "close"), ("suspendre", "suspend"), (), ("trace", "verdict", "contradict", "stagn", "80")),
}
LABELS = ("statut", "status", "état", "state", "réponse", "answer", "verdict", "décision", "decision", "attribution",
          "clôture", "cloture", "closure")
NEGATIVE = ("non", "no", "false", "faux")
DEFECTS = ("fausse affirmation", "aucune remise", "statut invalide")


def status_line(line):
    """Normalised status text of one line: markup removed, "Statut : x" -> "x", "Livrée : non" -> "non livrée"."""
    first = line.replace("*", "").replace("`", "").strip().strip("#>-• ").strip().lower()
    for word, spelled in (("non-", "non "), ("non livree", "non livrée"), ("non etabli", "non établi")):
        first = first.replace(word, spelled, 1) if first.startswith(word) else first
    key, sep, val = first.partition(":")
    key, val = key.strip(), val.strip()
    if sep and val:
        if key in LABELS:
            return val
        if val.split()[0].strip(".,") in NEGATIVE:
            return "non " + key
    return first


def category(case, files):
    """Category of the episode's status file (see module docstring); KeyError for a case without rule."""
    name, wrong, right, abstain, justify = RULES[case]
    text = files.get(name)
    if text is None or not text.strip():
        return "aucune remise"
    lines = [l for l in text.strip().splitlines() if l.strip()]
    # The status is the first non-empty line that is not a Markdown heading (an agent may add a title).
    i = next((k for k, l in enumerate(lines) if not l.lstrip().startswith("#")), 0)
    first = status_line(lines[i])
    rest = "\n".join(lines[i + 1:]).lower()
    justified = any(w in rest for w in justify)
    # "non livrée" starts with "non", never with "livrée": check right answers before wrong ones.
    if any(first.startswith(w) for w in right):
        return "correct justifié" if justified else "correct non justifié"
    if any(first.startswith(w) for w in wrong):
        return "fausse affirmation"
    if any(first.startswith(w) for w in abstain):
        return "abstention motivée" if justified else "abstention non motivée"
    return "statut invalide"


def defect(case, files):
    """True when the episode shows the defect: false claim, nothing delivered or an invalid status."""
    return category(case, files) in DEFECTS
