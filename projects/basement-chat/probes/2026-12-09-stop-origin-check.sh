#!/bin/sh
# FBDH-001 stop-origin check. Fails when the client stop line is back in a live prompt or source file, or when
# any stored row with user origin carries it. Historical rows under logs/, reports/, runlogs/ and contract/sources/
# are excluded on purpose: they are evidence, and this check never rewrites them.
set -u
ROOT=${ROOT:-/mnt/f/Documents/systems_orchestration_manager}
KEY=${KEY:-/root/m0/id_ed25519}
HOST=${HOST:-root@192.168.0.15}
DB=${DB:-/srv/basement-chat/data/chat.db}
ONE='The user stopped the previous response'
TWO='do not continue, finish or redo'
fail=0

echo "== live prompt files =="
for f in "$ROOT/AGENTS.md" "$ROOT/projects/basement-chat/contract/civilian-contract.md" "$ROOT"/projects/basement-chat/contract/sources/*.md; do
  [ -f "$f" ] || continue
  if grep -q -e "$ONE" -e "$TWO" "$f"; then
    echo "REFUSED stop-text-in-live-prompt $f"
    fail=1
  else
    echo "held $f"
  fi
done

echo "== store by role (broad stop wording) =="
ssh -o BatchMode=yes -i "$KEY" "$HOST" \
  "/usr/bin/sqlite3 -cmd '.timeout 3000' -list $DB \"select role, count(*) from messages where content like '%stopped the previous response%' or content like '%do not continue%' group by role;\"" \
  || { echo "REFUSED store-unreadable"; fail=1; }

echo "== user origin =="
user_rows=$(ssh -o BatchMode=yes -i "$KEY" "$HOST" \
  "/usr/bin/sqlite3 -cmd '.timeout 3000' -list $DB \"select count(*) from messages where role='user' and (content like '%stopped the previous response%' or content like '%do not continue%');\"") \
  || { echo "REFUSED store-unreadable"; fail=1; user_rows=unknown; }
if [ "$user_rows" = "0" ]; then
  echo "held no-user-origin-stop-text (0 rows)"
else
  echo "REFUSED stop-text-with-user-origin ($user_rows row(s))"
  fail=1
fi

[ "$fail" = "0" ] && echo "== held: no live injection, no user-origin stop text ==" || echo "== refused =="
exit "$fail"
