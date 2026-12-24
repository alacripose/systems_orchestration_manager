devkit: cover the real lock, and stop a green run from certifying nothing

The third adversarial review of #202 (merged as 313a105) measured eight defects on
the merged kit. This lands the fixes in the review's own priority order. Every
finding was re-measured before it was fixed.

P0  the cross-process lock had no test at all

    Neutralising _exclusive left the suite at 10 passed, because the only race
    test used 8 threads and _PROCESS_LOCK alone satisfies that. Added
    test_process_writers_do_not_fork: six real OS processes, 30 rows, and
    broken_links == []. Removing _exclusive now fails it.

    The same measurement showed the other half: removing _PROCESS_LOCK still
    passes, at 32 threads x 20 rows (640/640 rows, 0 broken). So that lock is
    not under-tested, it protects nothing measurable -- within one process the
    file lock already serialises the writers. It is kept, because the kit also
    runs where fcntl is the implementation and one machine's msvcrt behaviour
    does not prove another's. It is documented as an optimisation, with the
    measurement in the comment. There is deliberately no test for it: a test
    whose subject cannot fail is the defect listed as P2 below.

P0  driver_turn() certified a turn it could not see

    It read the call's arguments -- a request naming a path -- rather than the
    artifact on disk. So a handler that silently wrote nothing still reported
    held. It now clears artifacts/cua-devkit/driver_turn.txt BEFORE the turn
    runs and requires it afterwards. Both directions measured: the review's
    no-op _write_file mutation yields "driver-turn": false; a working turn
    yields true.

P1  the ticket documented a deleted feature

    docs/TICKET-LEDGER-LOCK.md named _attest(), four refusals and three
    acceptance tests that are not in the kit. Annotated and explained rather
    than deleted, so the removal stays readable.

P1  five stale copies of a comment about the removed check, with dead blank
    lines left behind.

P1  WRITE_ROUTES named routes the handlers do not take

    Measured by calling each handler: debian_transport writes no file,
    surface_admit and surface_admit_dual write no file, write_file appends a
    row on every call. The route column now says what was measured. A route
    value of "none" means the handler writes nothing itself; the one-line
    delegations are that case.

P2  a route assertion that could not fail, because MUTATING is derived from
    WRITE_ROUTES.

P2  end_to_end asserted over a probe_out.txt it never cleared. So a seeded
    artifact made it pass while the probe did nothing.

Retraction: ac0d4a9's message claimed that removing write_file or
surface_admit_dual fails the suite. Measured, both still returned 10 passed.
The claim was wrong and this commit does not repeat it.

Verified on 313a105 + this change: 11 tests pass, reproduce exits 0 held, and
removing the file lock fails test_process_writers_do_not_fork.
