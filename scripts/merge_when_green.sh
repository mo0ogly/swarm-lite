#!/usr/bin/env bash
# Merge a pull request once its checks are green. Usage: merge_when_green.sh NUMBER [OWNER/REPO]
# The Linux and Windows checks (seven, or four on a branch older than the three parts of the campaign tests) and the website build must be SUCCESS. A macOS check that is queued, running or cancelled does
# not block; one that failed does. "Publish to GitHub Pages" is always skipped on a pull request and is ignored.
# The merge is tied to the checked commit. Exit 0 merged, 2 a real failure, 3 merge refused.
set -u; pr=${1:?pull request number}; R=${2:-mo0ogly/swarm-lite}
while :; do
  v=$(gh pr view "$pr" -R $R --json headRefOid,statusCheckRollup --jq '
    .headRefOid as $h | .statusCheckRollup | map(select((.name == "Publish to GitHub Pages" and .conclusion == "SKIPPED")|not)) |
    map({mac: (.name|startswith("macos")), four: (.name|test("^(ubuntu|windows)")), c: (.conclusion // "")}) |
    (map(select(.mac|not))) as $o | (map(select(.mac))) as $m |
    (if ($o|any(.c != "" and .c != "SUCCESS")) or ($m|any(.c != "" and .c != "SUCCESS" and .c != "CANCELLED")) then "red"
     elif ([($o|map(select(.four))|length)] | inside([4, 7])) and ($o|all(.c == "SUCCESS")) then "go" else "wait" end) + " " + $h') || v="wait -"
  case $v in go*) break ;; red*) echo "PR $pr NOT MERGED: a check failed"; exit 2 ;; esac
  sleep 30
done
gh pr merge "$pr" -R $R --merge --match-head-commit "${v#go }" || { echo "PR $pr NOT MERGED: refused"; exit 3; }
gh pr view "$pr" -R $R --json state,mergeCommit --jq '"PR '"$pr"' \(.state) \(.mergeCommit.oid[0:7])"'
