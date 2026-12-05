// The calls the SWF game playback run performs through the devkit's act
// surface. Written as a generator so the patch's diff is one literal rather
// than an escaped JSON line a person cannot read afterwards.
//
// The patch is the legacy loader's lesson made mechanical: each `DoAction` /
// `DoInitAction` record is its own program, and records merged onto one lane
// are rebased so a `jump` inside one record never lands in another game's
// record.
import fs from 'node:fs';

const office = 'F:/Documents/systems_orchestration_manager';
const project = `${office}/projects/swf-cell-runtime`;

const patch = `diff --git a/src/swf.rs b/src/swf.rs
--- a/src/swf.rs
+++ b/src/swf.rs
@@ -1,16 +1,30 @@
             Tag::Unreadable(reason) => unreadable_shapes.push(reason),
             // A frame's action record belongs to **that frame**, and an init
             // record belongs to the movie's first frame: collecting them into
             // the frame list would attribute a \`stop\` to the wrong frame.
+            //
+            // Each record is its own program: a \`jump\` or an \`if\` states
+            // its target relative to its record. Records merged onto one lane
+            // run in file order, so their offsets are rebased onto that lane;
+            // without the rebase two records' offsets collide and a jump lands
+            // in another game's record. That is the difference the legacy
+            // loader already carried.
             Tag::Actions { init, instructions } => {
                 script_records += 1;
                 if init {
-                    inits.extend(instructions);
+                    let base = inits.len();
+                    inits.extend(instructions.into_iter().map(|mut instruction| {
+                        instruction.offset += base;
+                        instruction
+                    }));
                 } else {
-                    scripts
+                    let lane = scripts
                         .entry(tags.iter().filter(|tag| matches!(tag, Tag::ShowFrame)).count())
-                        .or_default()
-                        .extend(instructions);
+                        .or_default();
+                    let base = lane.len();
+                    lane.extend(instructions.into_iter().map(|mut instruction| {
+                        instruction.offset += base;
+                        instruction
+                    }));
                 }
             }
             tag => tags.push(tag),
diff --git a/probes/play_input.rs b/probes/play_input.rs
--- a/probes/play_input.rs
+++ b/probes/play_input.rs
@@ -1,9 +1,12 @@
     let root = std::env::args()
         .nth(1)
         .map(PathBuf::from)
         .unwrap_or_else(|| PathBuf::from("input"));
-    let reports = PathBuf::from("reports");
+    let reports = std::env::args()
+        .nth(2)
+        .map(PathBuf::from)
+        .unwrap_or_else(|| PathBuf::from("reports"));
     let frames_dir = reports.join("frames").join("input");
     let receipt_path = reports.join("input-receipt.json");
`;

const calls = [
  {
    method: 'list_dir',
    params: { path: 'projects/swf-cell-runtime/input/BTD5Dfree', ticket: 'SWF-GAME-1' },
  },
  {
    method: 'judge',
    params: {
      candidate: 'projects/swf-cell-runtime/patch-swf-per-record.diff',
      ticket: 'SWF-GAME-2',
    },
  },
  {
    method: 'write_file',
    params: {
      path: 'projects/swf-cell-runtime/patch-swf-per-record.diff',
      content: patch,
      ticket: 'SWF-GAME-2',
    },
  },
  {
    method: 'run_script',
    params: {
      program: 'git',
      args: ['-C', project, 'apply', '--recount', 'patch-swf-per-record.diff'],
      ticket: 'SWF-GAME-3',
    },
  },
  {
    method: 'run_script',
    params: {
      program: 'cargo',
      args: ['build', '--release', '--manifest-path', `${project}/Cargo.toml`],
      ticket: 'SWF-GAME-4',
    },
  },
  {
    method: 'run_script',
    params: {
      program: `${project}/target/release/swf-play-input.exe`,
      args: [`${project}/input`, `${project}/reports`],
      ticket: 'SWF-GAME-5',
    },
  },
];

fs.writeFileSync(
  'evidence/swf-game-calls.jsonl',
  calls.map((call) => JSON.stringify(call)).join('\n') + '\n',
);
console.log(`${calls.length} call(s) written`);
