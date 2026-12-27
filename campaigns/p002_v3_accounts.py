"""Read-only precheck of the two accounts that variant E of P0-02 V3 needs: one for the agent, one for the judge.

``inspect_accounts()`` reads the account and group databases and changes nothing: it creates no account, asks for no
privilege and starts no process. A success is a necessary condition only. It never authorises a launch, and it does not show
that files, processes or credentials are really separated: that needs its own test, run under the two accounts.

Not checked, because ``pwd`` and ``os.getgrouplist`` do not tell: whether an account comes from the local files or from a
directory service, password state, SSH keys, sudo rules, scheduled jobs, file permissions and ACLs.
"""
import os
import pwd

AGENT, JUDGE = "lite-v3-agent", "lite-v3-judge"
# Shells that refuse a session. An empty field means /bin/sh, so it is not in the list; an unknown shell is refused too.
NO_LOGIN = frozenset({"/usr/sbin/nologin", "/sbin/nologin", "/usr/bin/nologin", "/bin/nologin", "/usr/bin/false", "/bin/false"})


def _groups(name, gid):
    """Every group id of an account, its primary group included; RuntimeError when they cannot be read."""
    try:
        return set(os.getgrouplist(name, gid))
    except OSError:
        raise RuntimeError("the groups of an account cannot be read") from None


def _operator():
    """(user ids, group ids) of the caller; RuntimeError for root, whose run would hide who the operator is."""
    uids = {os.getuid(), os.geteuid()}
    if 0 in uids:
        raise RuntimeError("run this check as the operator, not as root")
    gids = {os.getgid(), os.getegid(), *os.getgroups()}
    for uid in uids:
        try:
            entry = pwd.getpwuid(uid)
        except KeyError:
            raise RuntimeError("the operator has no account entry") from None
        gids |= _groups(entry.pw_name, entry.pw_gid)
    return uids, gids


def _dedicated(name, operator_uids, operator_gids):
    """(user id, primary group id) of one dedicated account; RuntimeError on the first criterion that is not met."""
    try:
        entry = pwd.getpwnam(name)
    except KeyError:
        raise RuntimeError(f"{name}: account missing") from None
    if entry.pw_uid == 0 or entry.pw_gid == 0:
        raise RuntimeError(f"{name}: root user or root group")
    if entry.pw_uid in operator_uids:
        raise RuntimeError(f"{name}: same user id as the operator")
    if any(other.pw_uid == entry.pw_uid and other.pw_name != name for other in pwd.getpwall()):
        raise RuntimeError(f"{name}: user id shared with another account")
    if _groups(name, entry.pw_gid) != {entry.pw_gid}:
        raise RuntimeError(f"{name}: additional groups")
    if entry.pw_gid in operator_gids:
        raise RuntimeError(f"{name}: group shared with the operator")
    if entry.pw_shell not in NO_LOGIN:
        raise RuntimeError(f"{name}: interactive login shell, or unknown shell")
    return entry.pw_uid, entry.pw_gid


def inspect_accounts():
    """Return ``(agent_uid, judge_uid)`` when both accounts meet every criterion.

    To be called by the operator, not by root. Each account must exist, be neither root nor the operator, have a user id of its
    own, belong to its primary group only, and have a shell that refuses a session. The two user ids and the two groups must
    differ, and the operator must belong to neither group.

    Raises RuntimeError otherwise. The message names the expected account and the criterion, never an id, a path or another
    account. No side effect. The answer holds at the time of the call only, and is not an approval to launch anything.
    """
    operator_uids, operator_gids = _operator()
    agent_uid, agent_gid = _dedicated(AGENT, operator_uids, operator_gids)
    judge_uid, judge_gid = _dedicated(JUDGE, operator_uids, operator_gids)
    if agent_uid == judge_uid:
        raise RuntimeError("the two accounts have the same user id")
    if agent_gid == judge_gid:
        raise RuntimeError("the two accounts share a group")
    return agent_uid, judge_uid
