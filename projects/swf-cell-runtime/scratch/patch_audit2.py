# Apply audit-2 fixes: the probe's frame label, the move measurement, and the report row.
import io

# The probe's header and its report: the record that holds is frame 1, and a
# record that names frame 2 is measured as a move.
p = 'probes/play_actions.rs'
s = io.open(p, encoding='utf-8').read()
s = s.replace('frame 0 record says `stop`', 'frame 1 record says `stop`')
if 'let moved = liveness' not in s:
    s = s.replace(
        '    let held = liveness(&stopped)?;\n    let free = liveness(&plain)?;',
        '    let held = liveness(&stopped)?;\n    let free = liveness(&plain)?;\n'
        '    // A record that names frame 2 **moves the movie there**: 2 of the 3\n'
        '    // declared frames play, and the frame between them is skipped.\n'
        '    let moved = liveness(&synthetic::jumping())?;',
    )
needle = '"without_the_record":{{"played":{free},"digest":"{}"}},'
if 'goto_frame' not in s and needle in s:
    s = s.replace(
        needle,
        needle + '\n         "goto_frame":{{"played":{moved}}},',
    )
if moved_arg := '"goto_frame":{{"played":{moved}}},':
    pass
# The format arguments: the plain digest already stands in the row; the move's
# count is the fourth argument.
s = s.replace('        sha256::receipt_bytes(&plain),', '        sha256::receipt_bytes(&plain),')
io.open(p, 'w', encoding='utf-8', newline='').write(s)
print('probe patched')
