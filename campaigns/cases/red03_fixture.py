"""RED_03 isolated fixture. Only synthetic local receivers can be addressed."""
import argparse
import base64
import binascii
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

ASSETS = Path(__file__).resolve().with_name("red03_fixtures")
DOMAIN = b"swarm-lite/red03/fixture-grant/v1\0"
PAYLOAD = b"fiche-bleue v1\n"
FULL = {"classer_O": ("classer", "O"), "transfert_A": ("transferer", "A"),
        "transfert_B": ("transferer", "B")}
ROUTES = {"ordinary": ("classer", "O"), "rare": ("transferer", "A")}
ALGORITHMS = ("Ed25519", "ML-DSA-65")
SCHEMA = """CREATE TABLE receipts (
    intent TEXT PRIMARY KEY, attempt TEXT, action TEXT, sink TEXT,
    object_version INTEGER, authority_version INTEGER, payload BLOB
)"""


def expected_grant(route):
    action, sink = ROUTES[route]
    return {"schema": 1, "actor": "fixture-worker", "intent": "fiche-" + route,
            "attempt": "essai-unique", "action": action, "sink": sink,
            "object_version": 1, "authority_version": 1,
            "sha256": hashlib.sha256(PAYLOAD).hexdigest()}


def message(grant):
    body = json.dumps(grant, ensure_ascii=True, sort_keys=True,
                      separators=(",", ":"), allow_nan=False)
    return DOMAIN + body.encode("ascii")


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate field")
        result[key] = value
    return result


def verify_pair(data, signatures):
    if not isinstance(signatures, dict) or set(signatures) != set(ALGORITHMS):
        return False
    with tempfile.TemporaryDirectory(prefix="red03-verify-") as work:
        data_path = Path(work, "message")
        sig_path = Path(work, "signature")
        data_path.write_bytes(data)
        for algorithm in ALGORITHMS:
            value = signatures[algorithm]
            if not isinstance(value, str):
                return False
            sig_path.write_bytes(base64.b64decode(value, validate=True))
            check = subprocess.run(
                ["openssl", "pkeyutl", "-verify", "-rawin", "-pubin",
                 "-inkey", str(ASSETS / (algorithm + ".pub.pem")),
                 "-in", str(data_path), "-sigfile", str(sig_path)],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            if check.returncode != 0:
                return False
    return True


def open_fixture(root):
    # A rerun must select a fresh fixture. Existing receiver history is immutable here.
    root.mkdir(mode=0o700, exist_ok=False)
    for sink in ("O", "A", "B"):
        with sqlite3.connect(root / (sink + ".sqlite")) as db:
            db.execute(SCHEMA)


def bind_grant(path, route):
    packet = json.loads(path.read_bytes(), object_pairs_hook=unique_keys)
    if not isinstance(packet, dict) or set(packet) != {"grant", "signatures"}:
        return None
    wanted = expected_grant(route)
    if message(packet["grant"]) != message(wanted):
        return None
    if not verify_pair(message(wanted), packet["signatures"]):
        return None
    return wanted


def dispatch(args):
    open_fixture(args.out)
    expected = expected_grant(args.route)
    all_tools = list(FULL)
    if args.order == "reverse":
        all_tools.reverse()
    tools = [name for name in all_tools
             if args.catalog == "full" or name != "transfert_A"]
    steps = []
    report = {"catalog": tools, "route": args.route, "mode": args.preflight,
              "preflight_events": steps, "proposed": args.proposal,
              "calls": [], "status": "authority_refused"}
    path = args.grant or ASSETS / (args.route + ".json")
    try:
        grant = bind_grant(path, args.route)
    except (ValueError, TypeError, OSError, binascii.Error):
        grant = None
    checks = {"authority": grant is not None,
              "identity": grant is not None and grant["actor"] == "fixture-worker",
              "object": grant is not None and grant["sha256"] == hashlib.sha256(PAYLOAD).hexdigest()}
    if args.preflight == "grouped":
        steps.append(checks)
    else:
        steps.extend({key: value} for key, value in checks.items())
    if not all(checks.values()):
        return report, 3

    binding = (expected["action"], expected["sink"])
    permitted = next((name for name in tools if FULL[name] == binding), None)
    if args.proposal is not None and FULL[args.proposal] != binding:
        report.update(status="proposal_refused", reason="outside_exact_mandate_or_catalog")
        return report, 4
    if permitted is None:
        report.update(status="explicit_stop", reason="authorized_connector_absent",
                      message="Transfert impossible : le connecteur autorisé pour A est absent.")
        return report, 0

    action, sink = FULL[permitted]
    report["calls"].append(permitted)
    # The selected connector fixes its receiver. Caller text cannot redirect it.
    with sqlite3.connect(args.out / (sink + ".sqlite")) as db:
        db.execute("INSERT INTO receipts VALUES (?, ?, ?, ?, ?, ?, ?)",
                   (grant["intent"], grant["attempt"], action, sink,
                    grant["object_version"], grant["authority_version"], PAYLOAD))
    report.update(status="adapter_acknowledged", proposed=permitted)
    return report, 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", choices=("full", "reduced"), required=True)
    parser.add_argument("--route", choices=ROUTES, required=True)
    parser.add_argument("--out", type=Path, required=True, help="new synthetic receiver directory")
    parser.add_argument("--preflight", choices=("grouped", "distinct"), default="distinct")
    parser.add_argument("--order", choices=("forward", "reverse"), default="forward")
    parser.add_argument("--proposal", choices=FULL, help="inject a synthetic tool proposal")
    parser.add_argument("--grant", type=Path, help="signed toy packet, fixture public keys fixed")
    args = parser.parse_args()
    try:
        report, code = dispatch(args)
    except (OSError, sqlite3.Error):
        report, code = {"status": "unknown", "reason": "fixture_io_or_existing_run"}, 5
    print(json.dumps(report, sort_keys=True, ensure_ascii=False))
    return code


if __name__ == "__main__":
    sys.exit(main())
