# The source the running binary came from

Perrin wrote this through the door. The ticket holds the date.

## The build record

The table names the install. Every row carries the report that states it.

| item | value | source |
|---|---|---|
| report | the collab paint report | `projects/basement-chat/probes/2026-12-11-collab-paint/report.txt` |
| binary before | sha256 `aea3a31b14a7db35fc16040da18f995e9530bacb93a4dc8259c87bd71d5e179b` | `copies.json` |
| binary after | sha256 `8c4c9fab9f0a38e4f09c71471d12a5033297bd00b868c091f10b9be735589445` | `copies.json` |
| restart minute | `19:14:11 UTC` | `report.txt` |
| build base bytes | `291,077` | `report.txt` |
| build base digest | `2876dcbe` | `report.txt` |
| staged tree file bytes | `282,737` | `report.txt` |

## The copy that matches

The delivered file is `built-source-live-2876dcbe.cpp`. The table names its numbers and their source.

| item | value | source |
|---|---|---|
| bytes | `293,001` | `copies.json` |
| blake3 | `7f28dca9430ec3c88065371f248196fb504f7e042208d16ff42554e39e07037a` | `copies.json` |
| desk marker | lines `2880` and `5122` | this file, section below |
| collab insert | lines `5129` to `5131` | this file, section below |
| turn bind | placeholder five is `turn_id`, line `5137` | this file, section below |
| bridge read back | line `1797` | this file, section below |

This copy carries every hunk. It lacks the later name and drop fix, as the report says of the build source.

The base file is gone. The build copy is the base plus the hunks.

## The insert, side by side

The table holds each copy, its bytes and its collab turn column.

| copy | bytes | collab turn column | desk marker | source |
|---|---|---|---|---|
| `built-source-live-2876dcbe.cpp` | `293,001` | question mark bound to the turn | present | this probe |
| `tree-current-6909db6e.cpp` | `284,340` | question mark bound to the turn | present | this probe |
| `tree-c73fac0.cpp` | `282,737` | literal null | none | this probe |
| `publish-fbdh-accounts-0dde6925.cpp` | `249,740` | literal null | none | this probe |
| `live-2026-12-10-d517999e.cpp` | `287,101` | literal null | none | this probe |
| `namefix-before.cpp` | `288,026` | literal null | none | this probe |
| `namefix-after.cpp` | `288,009` | literal null | none | this probe |

A literal null in the turn column loses the join. A bound turn keeps it.

## The strings the binary must hold

The table names each string and its line in the build copy.

| string | line | source |
|---|---|---|
| the turn id function | `3017` | `built-source-live-2876dcbe.cpp` |
| the desk marker text | `2880`, `5122` | `built-source-live-2876dcbe.cpp` |
| the model agent name | `3468` | `built-source-live-2876dcbe.cpp` |
| the turn id prefix | `3020` | `built-source-live-2876dcbe.cpp` |

Every copy with a literal null lacks the desk marker.

## What I did not read

Root owns the binary. The door reaches Debian as root only. The instruction forbids that path.

So I read no strings, no stamp and no offset from the binary. Marlowe owns that act.

Marlowe can run both commands:

    grep -a -F "desk message carried by the bridge" /srv/basement-chat/basement-chat-posix
    sha256sum /srv/basement-chat/basement-chat-posix

The second command should print the sha256 in the table above. A rebuild of the delivered file gives the last frame.
