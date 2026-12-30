#!/bin/bash
# Hearth fleex install. Dry run prints every path and unit it would write and changes nothing.
# Apply re-execs through one sudo line so Ala enters her password at that line.
set -eu
ROOT=/srv/external-family-chat
SERVICE_USER=hearth
PORT=8444
UNIT_DIR=/etc/systemd/system
SOURCE=${HEARTH_SOURCE:-/srv/external-family-chat-sandbox}
MODE=dry
if [ "${1:-}" = "--apply" ]; then MODE=apply; fi
if [ "$MODE" = apply ] && [ "$(id -u)" -ne 0 ]; then
  printf '%s\n' 'SUDO LINE: Ala enters her sudo password here for --apply.'
  exec /usr/bin/sudo /usr/bin/bash "$0" --apply
fi
say_dry() { printf 'DRY %s\n' "$*"; }
for d in "$ROOT" "$ROOT/app" "$ROOT/web" "$ROOT/web/pages" "$ROOT/data" "$ROOT/logs"; do
  if [ "$MODE" = dry ]; then
    say_dry "path $d mode 0750 owner $SERVICE_USER"
  else
    /usr/bin/install -d -m 0750 -o "$SERVICE_USER" -g "$SERVICE_USER" "$d"
  fi
done
if [ "$MODE" = dry ]; then
  say_dry "path $ROOT/secret mode 0700 owner $SERVICE_USER"
else
  /usr/bin/install -d -m 0700 -o "$SERVICE_USER" -g "$SERVICE_USER" "$ROOT/secret"
fi
if [ "$MODE" = dry ]; then
  say_dry "user $SERVICE_USER"
else
  id -u "$SERVICE_USER" >/dev/null 2>&1 || /usr/sbin/useradd --system --home-dir "$ROOT" --shell /usr/sbin/nologin --user-group "$SERVICE_USER"
fi
copy_file() {
  src="$1"
  dst="$2"
  mode="$3"
  if [ -f "$src" ]; then
    if [ "$MODE" = dry ]; then
      say_dry "copy $src -> $dst mode $mode"
    else
      /usr/bin/install -m "$mode" -o "$SERVICE_USER" -g "$SERVICE_USER" "$src" "$dst"
    fi
  else
    printf 'MISSING %s\n' "$src"
  fi
}
copy_file "$SOURCE/app/hearth-posix" "$ROOT/app/hearth-posix" 0755
copy_file "$SOURCE/app/hearth_posix.cpp" "$ROOT/app/hearth_posix.cpp" 0644
copy_file "$SOURCE/app/hearth-commons-up.mjs" "$ROOT/app/hearth-commons-up.mjs" 0644
copy_file "$SOURCE/app/hearth-fleex-tunnel-start.sh" "$ROOT/app/hearth-tunnel-start.sh" 0755
copy_file "$SOURCE/web/index.html" "$ROOT/web/index.html" 0644
copy_file "$SOURCE/web/pages/sign-up.html" "$ROOT/web/pages/sign-up.html" 0644
copy_file "$SOURCE/web/pages/sign-in.html" "$ROOT/web/pages/sign-in.html" 0644
copy_file "$SOURCE/web/pages/reset.html" "$ROOT/web/pages/reset.html" 0644
if [ "$MODE" = dry ]; then
  say_dry "unit $UNIT_DIR/hearth.service"
else
  printf '%s\n' \
    '[Unit]' \
    'Description=Hearth chat server on port 8444' \
    'Documentation=file:///srv/external-family-chat/app/hearth_posix.cpp' \
    'After=network-online.target' \
    'Wants=network-online.target' \
    'StartLimitIntervalSec=0' \
    '' \
    '[Service]' \
    'Type=simple' \
    'User=hearth' \
    'Group=hearth' \
    'WorkingDirectory=/srv/external-family-chat' \
    'Environment=HOME=/srv/external-family-chat' \
    'ExecStart=/srv/external-family-chat/app/hearth-posix --host 127.0.0.1 --port 8444 --web /srv/external-family-chat/web --data /srv/external-family-chat/data --secret /srv/external-family-chat/secret --origin https://127.0.0.1:8444' \
    'ExecStartPost=/usr/bin/node /srv/external-family-chat/app/hearth-commons-up.mjs --secret /srv/external-family-chat/secret --port 8444' \
    'Restart=always' \
    'RestartSec=5' \
    'StandardOutput=append:/srv/external-family-chat/logs/service.log' \
    'StandardError=append:/srv/external-family-chat/logs/service.log' \
    'NoNewPrivileges=yes' \
    'ProtectSystem=strict' \
    'ProtectHome=yes' \
    'ReadWritePaths=/srv/external-family-chat' \
    'PrivateDevices=yes' \
    '' \
    '[Install]' \
    'WantedBy=multi-user.target' > "$UNIT_DIR/hearth.service"
  /usr/bin/chmod 0644 "$UNIT_DIR/hearth.service"
fi
if [ "$MODE" = dry ]; then
  say_dry "unit $UNIT_DIR/hearth-tunnel.service"
else
  printf '%s\n' \
    '[Unit]' \
    'Description=Hearth quick cloudflared tunnel to 8444' \
    'After=network-online.target hearth.service' \
    'Wants=network-online.target' \
    'StartLimitIntervalSec=0' \
    '' \
    '[Service]' \
    'Type=simple' \
    'User=hearth' \
    'Group=hearth' \
    'WorkingDirectory=/srv/external-family-chat' \
    'Environment=HOME=/srv/external-family-chat' \
    'ExecStart=/usr/bin/bash /srv/external-family-chat/app/hearth-tunnel-start.sh' \
    'Restart=always' \
    'RestartSec=5' \
    'StandardOutput=append:/srv/external-family-chat/logs/tunnel-systemd.log' \
    'StandardError=append:/srv/external-family-chat/logs/tunnel-systemd.log' \
    'NoNewPrivileges=yes' \
    'ProtectSystem=strict' \
    'ProtectHome=yes' \
    'ReadWritePaths=/srv/external-family-chat' \
    '' \
    '[Install]' \
    'WantedBy=multi-user.target' > "$UNIT_DIR/hearth-tunnel.service"
  /usr/bin/chmod 0644 "$UNIT_DIR/hearth-tunnel.service"
fi
ADDR="$ROOT/data/public-address.txt"
if [ "$MODE" = dry ]; then
  say_dry "file $ADDR owner $SERVICE_USER mode 0644"
else
  : > "$ADDR"
  /usr/bin/chown "$SERVICE_USER:$SERVICE_USER" "$ADDR"
  /usr/bin/chmod 0644 "$ADDR"
fi
KEY="$ROOT/secret/tokenrouter.key"
if [ -f "$KEY" ]; then
  KEY_STATE=present
else
  KEY_STATE=absent
fi
printf 'TokenRouter key: %s (%s)\n' "$KEY_STATE" "$KEY"
if [ "$MODE" = dry ]; then
  printf 'DRY complete: no changes made\n'
else
  /usr/bin/systemctl daemon-reload
  /usr/bin/systemctl enable hearth.service hearth-tunnel.service
fi
