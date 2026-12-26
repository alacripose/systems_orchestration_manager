# T-RUAN-0114: cleanup rows for kept binaries and copies

Buffy accepted the audit closure piece and assigned this cleanup ticket. Ruan copied the earlier cleanup rows here and added the shared build target row. Ruan deletes nothing now and changes no binary.

Ruan deletes the six items marked remove when space needs it only under one GiB free space. That deletion waits for a cleanup piece with its own ticket. This ticket authorizes no deletion now.

| Field | Value |
| --- | --- |
| Ticket | `T-RUAN-0114` |
| Source ticket | `T-RUAN-0111` |
| Earlier rows | `27` rows from `T-RUAN-0110` |
| Shared target row | `1` row |
| Total rows | `28` |
| Deletions now | `0` |

| Path | Digest | Size bytes | Purpose | Disposition |
| --- | --- | --- | --- | --- |
| `orchestration-devkit/target/release/devkit-example.exe` | `blake3:d207eaa8464491259fde2e072ba52a3d2a41189d2865161732eb2200fcfb7975` | `7571456` | live Option B door | retain as evidence |
| `orchestration-devkit/target/release/devkit-example.exe.previous` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `7217664` | door backup before the Option B swap | retain as rollback |
| `orchestration-devkit/target/release/devkit-example.exe.rollback-d96e3afe` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `7217664` | older door rollback copy | retain as rollback |
| `orchestration-devkit/target/bin/devkit-example.exe` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `7217664` | older door build copy | remove when space needs it |
| `orchestration-devkit/target/devkit-example.exe` | `blake3:86423ac68b93e0cea2ceabda1b153198ea8a577f7298b2b8e55010b66e5210a1` | `6467584` | older door build copy | remove when space needs it |
| `orchestration-devkit/devkit-marker.json` | `blake3:959c199e7f57a9b22c234430a9111c950ca84612d9e666fbdf551f9a1d67c75e` | `882` | live Option B marker | retain as evidence |
| `orchestration-devkit/devkit-marker.json.before-2026-12-16-swap` | `blake3:2ed4508cf5b5b7865e2a4f68403e9777ac1d885b4c09f720e221a37be5629d9d` | `816` | old marker before an earlier swap | retain as evidence |
| `orchestration-devkit/devkit-marker.json.before-2026-12-17-tamsin-identity-swap` | `blake3:b1371534aad197d61cd893b407e5501ba0d60f246f7c4a243a2c7e6fbfee77ea` | `816` | old marker before the identity swap | retain as evidence |
| `orchestration-devkit/devkit-marker.json.pending` | `blake3:410c22e11acdf0653a2df64a970443448e2ed46b635fd42405c6f2882b39315f` | `816` | old signed marker pending file | retain as evidence |
| `orchestration-devkit/devkit-marker.json.rollback-95d7259a` | `blake3:95d7259aeae89b6e12140eecc69ba72efffa0905f42f79bbe5dbacafa3b08943` | `816` | marker rollback backup | retain as rollback |
| `orchestration-devkit/devkit-marker.next.json` | `blake3:510313c5531d7e86e748af6822f129c848d32f4028b0fd1dc1adecb5166e9b92` | `816` | old signed marker next file | retain as evidence |
| `probes/T-RUAN-0107/proof/kept/old-door.exe` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | `7539200` | old Option A door kept for the proof ticket | retain as evidence |
| `probes/T-RUAN-0107/proof/kept/old-marker.json` | `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` | `816` | old Option A marker kept for the proof ticket | retain as evidence |
| `probes/T-RUAN-0107/proof/rollback-copy/orchestration-devkit/target/release/devkit-example.exe` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | `7539200` | old door in the proof rollback copy | retain as evidence |
| `probes/T-RUAN-0107/proof/rollback-copy/orchestration-devkit/devkit-marker.json` | `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` | `816` | old marker in the proof rollback copy | retain as evidence |
| `probes/T-RUAN-0108/kept/live-door-before-t108.exe` | `blake3:7ae25fcd2d35e33b00e51bbe8f0772517be150f62c35eb9b2f556e3e2141a13f` | `7539200` | old door rollback copy from the swap ticket | retain as rollback |
| `probes/T-RUAN-0108/kept/new-door-live-t108.exe` | `blake3:d207eaa8464491259fde2e072ba52a3d2a41189d2865161732eb2200fcfb7975` | `7571456` | copy of the live Option B door | retain as evidence |
| `probes/T-RUAN-0108/kept/new-marker-t108.json` | `blake3:959c199e7f57a9b22c234430a9111c950ca84612d9e666fbdf551f9a1d67c75e` | `882` | copy of the live Option B marker | retain as evidence |
| `probes/T-RUAN-0108/kept/old-marker-t108.json` | `blake3:eca7c2d9b65ebc5f2778ec785247a1fa5ada4ee4562dc06323ae357e8407ffdd` | `816` | copy of the old Option A marker | retain as evidence |
| `probes/T-RUAN-0108/proof/refusal-copy/original-marker.json` | `blake3:959c199e7f57a9b22c234430a9111c950ca84612d9e666fbdf551f9a1d67c75e` | `882` | copied live marker for the refusal proof | retain as evidence |
| `probes/T-RUAN-0108/proof/refusal-copy/broken-marker.json` | `blake3:deef17c955f4056b6a81526c40380f0e3b76066c41e0f8026c458061d0029a06` | `882` | broken copied marker for the refusal proof | retain as evidence |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/target/release/rollback-rehearsal.exe` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `7217664` | old rollback rehearsal binary | remove when space needs it |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/target/release/rollback-rehearsal.exe.previous` | `blake3:b1c2f02f3f70363ca43516a8db36992c640107f76816a96dad9fafa1ae851efb` | `7041024` | previous rollback rehearsal binary | remove when space needs it |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/target/release/swap-cut-0075.exe` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `7217664` | old swap cut rehearsal binary | remove when space needs it |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/target/release/swap-rehearsal-0075.exe` | `blake3:7a5188716ff5ef1df2f5b418a5b8cf63b5a306cbafe0d4d747a12b1236569001` | `7255040` | old swap rehearsal binary | remove when space needs it |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/target/release/swap-rehearsal-0075.exe.previous` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `7217664` | previous swap rehearsal binary | remove when space needs it |
| `lives/ruan/t-ruan-0057-llvm-install/orchestration-devkit/target/release/swap-rehearsal-0078.exe` | `blake3:d96e3afe6563621103f678b7789ec5d4cde2d47a2cf701055b0bf1f958509372` | `7217664` | old swap rehearsal binary | remove when space needs it |
| `F:/agent_god_build/targets/office/release/devkit-example.exe` | `blake3:d207eaa8464491259fde2e072ba52a3d2a41189d2865161732eb2200fcfb7975` | `7571456` | shared build target copy of the live door binary | retain as evidence |

Table rows carry path, digest, size, purpose and disposition. Ruan kept the earlier disposition for each copied row. The shared target row carries the live door digest.

This ticket changes no file on disk now. A later cleanup piece owns any deletion. Another process could change free space before then.
