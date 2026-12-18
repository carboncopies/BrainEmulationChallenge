# Spike analysis (first versions, Dec 6 2026)

The realism tester measures structure only. These two scripts measure recall dynamics from
the spike data in John's recall files (`raw_<net>_<training>_Gon.json` / `_Goff.json`) and
training files (`raw_<net>_<training>.json`), as found under `stdp_enc/runs/`. Both are
report-only: no targets are applied.

Definitions, decisions and first results are in the working doc "Realism tester: checking it on
the autoassociative example, then generalizing it" (https://claude.ai/artifact/TnhbUfL2cV2U8EgGLjFr8Z),
sections "Dynamic measures" and "Decisions log" (membership by outcome).

## engram_check.py

Engram membership by outcome. Arguments come in pairs: recall file, then its training file.

    python3 engram_check.py raw_G300W_trS_Gon.json raw_G300W_trS.json [more pairs ...]

- E: pyramidal cells that spiked during encoding (forced members plus any recruited cells).
- A member is retrieved in an event if it fires within 50 ms of cue onset (cue cells excluded).
- Retrieval probability per member: events where it was uncued and fired / events where it was uncued.
- Core at a cue size: members with retrieval probability >= 0.8.
- Non-member pyramidal spikes during recall, split into inside E and outside E (only outside E is spurious).

## dyn_measures.py

The dynamic measures, per cue kind (full, p75, p50, p25, p1, unrel, blank). Arguments: recall files.

    python3 dyn_measures.py raw_G300W_trS_Gon.json raw_G300W_trS_Goff.json

Reports: recall fraction per event; first-spike latency median and SD of retrieved members;
spikes per firing member and burst fraction (two spikes < 6 ms apart); event duration (cue onset
to last pyramidal spike within 500 ms, cue cells included); time from the first retrieved spike
to the next interneuron spike; pyramidal spikes 100-2500 ms after onset (late spikes); spikes
caused per cue spike for unrelated cues; background pyramidal rate outside the 500 ms windows.

Not yet implemented from the definitions: spontaneous retrieval counts (needs runs with
background input) and the side-by-side GABA-on/off comparison table (run both files and compare).
