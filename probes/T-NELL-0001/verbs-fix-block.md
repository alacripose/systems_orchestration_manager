The verbs run at 08:02:49 crashed the server. The first frame outside loader and game code is `dev.ensouled.body.PlayerMotor.start(PlayerMotor.java:58)`. Its caller is `dev.ensouled.mind.BodyMotorProxy.start(BodyMotorProxy.java:45)`.

The trace goes through `dev.ensouled.selftest.SelfTestDriver.issueProbe(SelfTestDriver.java:986)` from `probeJump` and `tickVerbs`. Line 986 starts the shared motor directly while the mind runs its own `move_to`. That second start makes `PlayerMotor.start` throw an uncaught `IllegalStateException`, and the server halts.

The crash is none of the three options. It is not a client-only handler on the server, nor a null block entity on a clicked block. It is not a swallowed handler either, because the server halts on the exception.

The fix sits on branch `nell/verbs-motor-probe` in `/var/minecraft/ensouled-26.4/port`. `AgentMind` gains `holdMotorForProbe()`, which interrupts the active intention and cancels the motor. Its `tick` returns while the hold lasts, and `releaseMotorForProbe()` clears it.

`SelfTestDriver.tickVerbs` takes the hold at stage 0, and `finish` cancels the probe motor and releases the hold. The branch build passed on Debian. On copy one the rebuilt jars stopped the crash, and jump and equip passed.

That run then failed `out_of_reach` because the copy held restored Ash off the plot. The branch holds no commit yet because Debian stopped answering SSH. Both copy folders remain on Debian.

The handoff run at 08:07:14 ended with `asked=false` and no exception trace. Its failing frame is `dev.ensouled.mind.AgentManager.spawnPlayer(AgentManager.java:417)`, which returns the live restored Ash body. Line 417 refuses a second Ash, and the requester stayed at rest until timeout.

On copy two the requester stood away from the plot. Handoff still failed with `asked=false`. Bram declined with `requester_not_in_sight`, and no exception appeared in the log.

The chest run at 08:07:26 failed at once with `far=null near=null`. Its frame is `PlayerInteractionHands.targets(PlayerInteractionHands.java:41)`, which centers the chest search on the body position. `SelfTestDriver.probeRefusals(SelfTestDriver.java:875)` reports `far=null near=null`, and line 875 calls that scan.

On fresh state the same probe perceived both chests and passed its refusal check. Copy two gave `reach=REFUSED/not_reachable operation=REFUSED/unsupported_operation sink_after=0` at 09:40:07. Copy one passed that check and failed later on empty chest stock.
