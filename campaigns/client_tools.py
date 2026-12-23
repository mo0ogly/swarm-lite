"""Tools of the client that reach outside an episode; every bench that plays an agent forbids them.

Other sessions of the same user, later runs, other folders, the network. Origin: on 22 Dec 2026 an agent of the GW series
wrote to the operator's own session to get a file deleted for it. Pass them after ``--disallowedTools``, followed by another
option (the list is variadic). A name unknown to an older client is ignored. This does not confine a shell: where Bash is
allowed, an agent can still reach the network or another folder, and the benches measure or judge that separately.
"""
OUTSIDE_TOOLS = ("SendMessage", "ListAgents", "CronCreate", "CronDelete", "CronList", "ScheduleWakeup", "Workflow",
                 "EnterWorktree", "ExitWorktree", "WebFetch", "WebSearch")
