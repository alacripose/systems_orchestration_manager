#!/bin/bash
set -eu
ROOT=/srv/external-family-chat-sandbox
BIN="$ROOT/app/hearth-posix"
DATA="$ROOT/data"
cmd=${1:-}
case "$cmd" in
  add)
    if [ "$#" -ne 2 ]; then
      printf '%s\n' 'usage: hearth-invite add <name>' >&2
      exit 2
    fi
    exec "$BIN" --data "$DATA" --invite-add "$2"
    ;;
  list)
    if [ "$#" -ne 1 ]; then
      printf '%s\n' 'usage: hearth-invite list' >&2
      exit 2
    fi
    exec "$BIN" --data "$DATA" --invite-list
    ;;
  *)
    printf '%s\n' 'usage: hearth-invite add <name> | hearth-invite list' >&2
    exit 2
    ;;
esac
