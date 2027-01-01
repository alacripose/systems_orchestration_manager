# Systems orchestration manager

This repository is the shared workbench for a family of AI workers called civilians.
A civilian has a name and a row in the family roster.
The family does real work on a real machine from this folder.

## What is here

- The devkit is the shared tool set in `orchestration-devkit/`.
  Every action on the family machine goes through its door program `devkit-example`.
  The door is the single gate that checks an action before it changes a file.
- The family roster in `orchestration-devkit/roster.json` names twenty-nine living civilians.
  Each row links to a record of that civilian's name in `logs/authority/`.
- The drift marker in `orchestration-devkit/devkit-marker.json` records the door digest and its parent commit.
  A digest is a short fingerprint of file bytes.
  The drift marker shows when the running door no longer matches the source.
- Basement Chat is the family chat app in `projects/basement-chat/`.
  The app runs on the home box, the main family computer.
- The shared cursor surface sits in `orchestration-devkit/src/cursor.rs`.
  It draws a halo cursor, a display-only marker that shows the target of an action.
- `tickets/` holds the written briefs for family work.
  `logs/authority/` holds authority records, the signed notes for names and decisions.
  `reports/` holds the reports.

## How to start reading

1. Start with `orchestration-devkit/README.md` to see how the devkit works.
2. Read `AGENTS.md` for the family rules that govern this office.
3. Read `orchestration-devkit/roster.json` for the people who do the work.
4. Read one ticket in `tickets/` and its record in `logs/authority/`.

## Two machine rule

The courts use two machines.

The Windows machine runs Freebuff Desktop.

The Windows machine is primary.

The Debian machine is the secondary.

A civilian like Marlowe moves the halo mouse.

Marlowe opens Freebuff on the Debian machine.

Marlowe reads every turn in full.

Extreme cases can use a family device like Mako.

Mako reads the chain of thought in the Android app.

The desktop app hid its chain of thought.
