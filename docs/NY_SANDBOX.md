# Confederation sandbox

Disposable fresh save only. Play MAM. Console: `event ny_sandbox.1 MAM` creates seven-member confederation only if all seven tags exist, are independent and are not already active members. Existing legacy compact may prevent setup; do not bypass the guard on a real save. `event ny_sandbox.2 MAM` resolves the current round early. `event ny_sandbox.3 MAM` simulates vacancy without killing the ruler. No automatic startup hooks. Reload the original save to reset; no destructive reset command.

Check member count, frozen mandates, candidate portraits, one ballot per member, two finalists, strength tie-break, elected realm, vacancy, save/reload. Actual mandates derive from territories; synthetic weights and automatic assertions are not yet implemented. Engine syntax and console invocation require runtime verification.
