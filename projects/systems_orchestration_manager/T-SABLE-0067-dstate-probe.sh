#!/bin/sh
# T-SABLE-0067 bounded Debian load and D-state probe.
date -u +%FT%TZ
cat /proc/loadavg
echo CPU1
grep '^cpu ' /proc/stat
sleep 3
echo CPU2
grep '^cpu ' /proc/stat
echo DCOUNT
ps -eo stat | grep -c '^D'
echo DSTATE
ps -eo pid,stat,pcpu,rss,comm,args --sort=-pcpu | awk 'NR==1 || $2 ~ /^[RD]/' | head -20
echo GITWAIT
ps -eo pid,stat,comm | awk '$2 ~ /^D/ && $3=="git" {print $1}' | head -8 | while read p; do
  echo "== $p"
  tr '\0' ' ' < /proc/$p/cmdline | cut -c1-320
  echo
  printf 'WCHAN '
  cat /proc/$p/wchan 2>/dev/null
  echo
  cat /proc/$p/stack 2>/dev/null | head -6
done
echo MOUNT
mount | grep '/mnt/f ' | head -2
