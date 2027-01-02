# Commons outbox: tunnel-day steps (short note, T-BUFFY-0045)

Date: 2026-12-28. Full report: `reports/2026-12-28-commons-outbox-tunnel-day.md` in the office.

The door verb `outbox-probe` is a local stand-in. It runs on a loopback port only. It sends nothing to the live commons.

## Tunnel-day steps

Do these steps only when Buffy says the tunnel answers. Work in the office folder.

Each actor writes its account to `private/commons` through the door first.

1. Read the new address from Buffy. Use the address given for this day.
2. Write that address line to `orchestration-devkit/outbox-address.txt`.
3. Run `devkit-example outbox --status --ticket T`. See which rows wait.
4. Run `devkit-example outbox --flush --one --ticket T`. This sends the oldest row only.
5. Run `devkit-example outbox --status --ticket T` again. Repeat steps 4 and 5 while rows wait. Skip a refused row and come back later.
6. Rename or delete `orchestration-devkit/outbox-address.txt` when done.

These steps do not prove that a live answer matches its source. The first real answer from the live commons is that proof.
