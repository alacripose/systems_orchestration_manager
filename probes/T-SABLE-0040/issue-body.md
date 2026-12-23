# T-SABLE-0040: answer the closed gate route

T-SABLE-0039 closed with one gate route still closed. The devkit stream refused the pinned Python gate with code `python-execution-surface-refused` and detail `F:/Documents/prose-fundamentals/tools/family_prose_gate.py would be an execution surface`.

This issue tracks one small Rust family program that packages the pinned gate script and runs it through the stream. The stream runs only the compiled program, never the bare Python script path.

Sable proves the runner with one passing file list and one refusing file list. Sable then runs the eight T-SABLE-0038 gate files through the stream and records the answer. The eight prose files stay unchanged.
