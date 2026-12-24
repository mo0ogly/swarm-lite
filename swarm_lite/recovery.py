"""Opt-in reconciliation of one interrupted external operation. Nothing in Swarm-Lite calls it by default.

After an interruption, a caller may not know whether its operation reached the recipient. ``reconcile`` asks the
recipient before any send, sends only when the recipient answers that it has nothing, asks again, then has the receipt
recorded. The caller supplies the three functions; this module opens no file, network connection or process.

Limits, which the caller must accept:
- It grants nothing: the operation must already be authorized.
- Calls for one operation must be strictly serial. Asking then sending is not atomic, so two concurrent calls can both send.
- The recipient's answer must be authoritative and current. If an accepted send is still in transit or not yet visible,
  the recipient answers "nothing" and a later call would send it again.
- One stable identifier per operation, kept across resumptions. Identical content under another identifier is another operation.
- This is not an exactly-once guarantee.
"""
from .ledger import _token


class RecoveryError(RuntimeError):
    """The operation is not reconciled; an operator decides what comes next. Nothing was retried.

    The message is a fixed diagnostic without identifier, reference or content. The original error, when there is one, is kept
    in ``__cause__``: it comes from the caller's functions and may hold private data, and so may a full traceback.
    ``sent`` is True when this call attempted the send: the effect may then exist. False says nothing about earlier calls.
    """

    def __init__(self, message, *, sent=False):
        super().__init__(message)
        self.sent = sent


def _observe(operation_id, lookup, sent):
    """Return the single reference held by the recipient, or None when it answers that it has nothing.

    Raise RecoveryError when it fails, stays silent, answers in another form or holds several receipts.
    """
    try:
        found = lookup(operation_id)
    except Exception as exc:
        raise RecoveryError("recipient lookup failed", sent=sent) from exc
    if found is None:
        raise RecoveryError("recipient did not answer", sent=sent)
    if type(found) is not list or not all(_token(reference) for reference in found):
        raise RecoveryError("malformed recipient answer", sent=sent)
    if len(found) > 1:
        raise RecoveryError("several receipts for one operation", sent=sent)
    return found[0] if found else None


def reconcile(operation_id, lookup, send, record):
    """Return the recipient's reference for this operation, after at most one send in this call.

    ``lookup(operation_id)``: list of the receipt references held by the recipient, [] when it has none, None when silent.
    ``send(operation_id)``: perform one send. Its return value is ignored: only a new lookup confirms the effect.
    ``record(operation_id, reference)``: persist the receipt locally. It is called again on every later call, so it must accept
    the same pair twice, and raise when it cannot persist. Its return value is ignored.

    Identifier and references: 1 to 64 ASCII letters, digits, "_", "." or "-", starting with a letter or a digit.

    Raise RecoveryError when the state is unavailable, malformed, multiple or unconfirmed after the send, and when ``send`` or
    ``record`` fails. After a failed ``record`` the effect exists; a later call finds it and records it without sending.
    KeyboardInterrupt and other exceptions outside ``Exception`` go through unchanged, with an unknown outcome.
    """
    if not _token(operation_id):
        raise RecoveryError("invalid operation identifier")
    reference = _observe(operation_id, lookup, False)
    sent = reference is None
    if sent:
        try:
            send(operation_id)
        except Exception as exc:
            raise RecoveryError("send failed, outcome unknown", sent=True) from exc
        reference = _observe(operation_id, lookup, True)
        if reference is None:
            raise RecoveryError("effect not confirmed after send", sent=True)
    try:
        record(operation_id, reference)
    except Exception as exc:
        raise RecoveryError("receipt not recorded", sent=sent) from exc
    return reference
