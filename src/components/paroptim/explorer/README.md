# Requirement explorer

A page for choosing a network requirement and seeing the cheapest Netmorph
parameter sets that meet it. It is the successor to Marianna's DiCE app
(`src/models/autoassociative/NetmorphParOptim/app`, Flask), reworked for the
pattern label:

| Marianna's app | This explorer |
| --- | --- |
| one label (usable_conns2, June data) | the pattern label under several definitions, chosen on the page |
| a required range typed by hand | K patterns, share of cues that must recall, largest pattern (overlap), chance that a grown network reaches K |
| DiCE counterfactuals near one query point | every feasible grid point, ranked by cost |
| the model's quantile lower bound | the model's spread and the seed-replicate scatter combined (the same rule as `paroptim.reach_probability`) |
| needs a running Flask server | a static page: any HTTP server, or published as an artifact |

## Use

    cd src/components/paroptim/explorer
    python3 -m http.server 8765

and open http://localhost:8765 (from another machine: `ssh -L 8765:localhost:8765 <vm>`).

On the page:

- **K**: the number of patterns the network must hold.
- **Share of cues**: a pattern counts when at least this share of its 4-cell
  cues recall it (8 of its cells fire).
- **Largest pattern**: 8 means disjoint 8-cell patterns; 12 lets a pattern grow
  to 12 cells and share up to 4 of them, while every pattern keeps 8 cells of
  its own (shared cells can be silenced per pattern by setting weights to 0).
- **Chance**: the probability that one grown network reaches K. 90% is the
  default; on Phase 2 (2026-12-18) this rule expected 22.8 of 24 runs to reach
  4 and 23 did. 50% means "the prediction reaches K".
- **Cheapest means**: fewest pyramidal cells, then fewest days, or the other
  way round.
- **Limits**: restrict any parameter to a range, e.g. a fixed number of days.
- **Build offset**: added to every prediction, for a build that grows
  differently from the one the samples came from.

The chart shows the cheapest network for each K, one line per share of cues.
The table lists the cheapest parameter sets for the chosen K. Sets that were
grown in Phase 2 show their results. *Copy rows* copies the sets as
tab-separated rows with a header, ready to paste into a samples sheet for
`gen_autonm_labels.py`. The page shows the labeler arguments of the
definition. The lower section shows how far to trust the model: fit, coverage,
seed scatter, model error ÷ scatter, and a check of the chance rule against
the Phase 2 runs.

## Data

`index.html` reads `data/<name>/`. `build.py` writes it from the settings file
and the relabeled definitions; the page fixes `<name>` in its `DATA`
constant:

    # 1. Label Phase 0 and the seed replicates under each definition
    #    (example folder; about 2.5 min per definition on 24 workers)
    src/models/autoassociative/NetmorphParOptim/relabel_definitions.sh
    # 2. Fit one model per definition and predict the grid (seconds each)
    ~/venvs/paroptim/bin/python build.py \
        ../../../models/autoassociative/NetmorphParOptim/pyrpyr_recall.settings.json \
        ../../../models/autoassociative/NetmorphParOptim/definitions

`data/` is generated and not committed. Each definition is one file of
237,600 grid points × 2 bytes (prediction × 10 and the trees' SD × 50),
base64; 255 marks an infeasible point.

What a definition can change without new simulations: the largest pattern,
the share of cues, and anything else `pattern_capacity.pattern_count`
computes from the Netmorph connectome on the server (cue size, recall size,
the synapse threshold). Add a definition by adding a loop value to
`relabel_definitions.sh` (or one `relabel_patterns.py -recall` call), then
rerun `build.py`. The page finds the definitions in `index.json`.

## For another pathway or model

`build.py` is generic: parameters, grid, feasibility, model and cost all come
from the settings file, and it reads any label column named by the settings'
`target`. The page is written for the pattern label (its wording, the
cue-share and pattern-size buttons, and the integer rule "reaches K above
K − ½"). For another label, copy the page and change the controls and the
wording. The arithmetic stays the same.
