# Deviations from PREREGISTRATION_std.md

- **S1 (tooling, before any sim):** the Python client checks that its route set matches the server. With the extra route `Simulation/SetSTD`, every client (unpatched PythonClient and the receptor-strength client) refused to connect ("API Checksum Mismatch").
  - Fix: `std_run.py` and `sc_run.py` add `'Simulation/SetSTD'` to the client's `_KNOWN_ROUTES` set at runtime. No client file was changed.
  - A real merge needs that one-line client change (and a `SetSTD` helper) next to the NES patch.
  - The first 3 launches failed at connect; no simulation was created.
- **S2 (prediction arithmetic, test 2):** the preregistered probe factors (0.847, 0.971, 1.000) treated the three probes as independent. They are sequential, and each probe depletes x as well, so the model predicts 0.847, 0.907, 0.999. Results are scored against the corrected values; the criterion "1 s probe ≥ 0.9 of the first EPSP" is unchanged.
- **S3 (queue incident, no effect on data):**
  - The first queue script was named `queue.py` and placed next to `std_run.py`. Each runner's stdlib `import queue` (pulled in by the client libraries) imported the scheduler instead, so a chain of 5 runner processes started, each stuck in that import.
  - They were killed after 3 min and none reached `CreateSimulation` (no `sim` line; their run folder held only the design symlinks and was removed).
  - Renamed to `grid_queue.py` and relaunched; the aborted log is `queue_aborted.log`.
  - Learning: never name a script after a stdlib module in a directory that is on `sys.path`.
