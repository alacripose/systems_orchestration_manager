# Insert a progress marker before a module selftest call, so a hung module names itself.
# Only the two plain call shapes are touched, and never the line after a cfg attribute.
{
  line = $0
  plain = (line ~ /^    for row in [a-z_]+::selftest\(\) \{$/) || (line ~ /^    rows\.extend\([a-z_]+::selftest\(\)\);$/)
  if (plain && previous !~ /^ *#\[cfg/) {
    if (match(line, /[a-z_]+::selftest\(\)/)) {
      name = substr(line, RSTART, RLENGTH - 9)
      printf "    eprintln!(\"selftest: %s\");\n", name
    }
  }
  print line
  previous = line
}
