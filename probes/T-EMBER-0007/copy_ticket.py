import pathlib
src=pathlib.Path("/mnt/f/Documents/systems_orchestration_manager/tickets/T-EMBER-0007.md")
dst=pathlib.Path("/mnt/f/Documents/systems_orchestration_manager/lives/ember/lifestream-restore/tickets/T-EMBER-0007.md")
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_bytes(src.read_bytes())
print(dst, len(src.read_bytes()))
