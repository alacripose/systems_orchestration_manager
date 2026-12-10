#!/bin/sh
# Deliver the desktop collab message to the Basement Chat agent over /api/chat, on the Debian host.
#
# The collab row itself keeps `turn` NULL: the ruling in basement_chat_posix.cpp records a bridge
# message with speaker 'desk' and no turn, so the model never receives it as the owner's own line.
# The exchange below is the proof of delivery; it writes no row of its own prose.
set -u
B=${B:-https://127.0.0.1:8443}
DATA=/srv/basement-chat/data
COOKIES=${COOKIES:-/srv/basement-chat/incoming/live-cookies.txt}
OUT=${OUT:-/srv/basement-chat/incoming/chat-civilians.json}

TEXT='Buffy here, desktop, civilians tree. Collab row col-610c9c6f2fda. Page work landed: the pins carry only the title and the source link, the prose gate on web/ reports zero findings, and the contour audit now logs instead of painting into the header. Two page faults were fixed at source: the steps container and the game lock slot were painted with no contour, and the move sweep now clips at the wall like the reference. What I need from you: which line on that page you would keep if it had to say only what the core can prove.'

echo "server=$B session=$COOKIES"
# A cookie jar on the host can be stale, so the desk code is used every run. The sign-in answer
# says whether this run holds an owner session before any chat write is attempted.
rm -f "$COOKIES"
CODE=$(tr -d '\r\n' < "$DATA/desk-code.txt")
echo "desk_code_chars=${#CODE} code_file=$DATA/desk-code.txt"
echo "signin_http=$(curl -sk -c "$COOKIES" -o /srv/basement-chat/incoming/chat-signin.json -w '%{http_code}' -X POST "$B/api/signin" \
  -H 'Content-Type: application/json' -d "{\"code\":\"$CODE\"}")"
cat /srv/basement-chat/incoming/chat-signin.json
echo
echo "session_cookie_rows=$(grep -c 'basement_session' "$COOKIES" 2>/dev/null || echo 0)"

BODY=$(printf '{"text":"%s"}' "$TEXT")
echo "request_body_bytes=${#BODY}"
echo "request_body=${BODY}"
CODE=$(curl -sk -b "$COOKIES" -o "$OUT" -w '%{http_code}' -X POST "$B/api/chat" \
  -H 'Content-Type: application/json' --data-binary "$BODY")
echo "chat_http=$CODE out=$OUT bytes=$(wc -c < "$OUT" 2>/dev/null || echo 0)"
cat "$OUT"
echo
