#!/bin/sh
# What the deployed binary itself contains, so a source line is not mistaken for a built behaviour.
# Runs on the Debian host.
for s in \
  "tool-call budget for this turn is spent" \
  "BASEMENT_CHAT_ROUNDS" \
  "turn-round-budget" \
  "said what you would do" \
  "could not be read as a message" \
  "every decoded byte" \
  "model-answer-empty" \
  "turn-no-act"
do
  n=$(strings /srv/basement-chat/basement-chat-posix | grep -c -F "$s")
  printf 'binary_has[%s]=%s\n' "$s" "$n"
done
printf 'old_binary_sha256=%s\n' "$(sha256sum /srv/basement-chat/basement-chat-posix | cut -d' ' -f1)"
printf 'bb_new_sha256=%s\n' "$(sha256sum /srv/basement-chat/bb.new 2>/dev/null | cut -d' ' -f1)"
