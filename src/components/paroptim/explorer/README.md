# Requirement explorer

A page for choosing a network requirement and seeing the cheapest Netmorph
parameter sets that meet it, for any pathway and model optimized with
`src/components/paroptim`. It is the successor to Marianna's DiCE app
(`src/models/autoassociative/NetmorphParOptim/app`, Flask):

| Marianna's app | This explorer |
| --- | --- |
| one label (usable_conns2, June data) | any label, under several definitions chosen on the page; several pathways or models in one page |
| a required range typed by hand | K, the label's definition, and the chance that one grown network reaches K |
| DiCE counterfactuals near one query point | every feasible grid point, ranked by cost |
| the model's quantile lower bound | the model's spread and the seed-replicate scatter combined (the same rule as `paroptim.reach_probability`) |
| needs a running Flask server and the analysis packages | a static page with its data in the repo: any computer with a browser |

## Use it on your laptop

The built data is committed (`data/`, about 1.4 MB for the Pyr-Pyr pathway),
so a checkout is enough; nothing else to install.

    git pull
    cd src/components/paroptim/explorer
    python3 -m http.server 8765

and open http://localhost:8765. With several datasets in `data/` the page
offers a choice; `?data=<name>` opens one directly.

Without Python: build a one-file copy and open it from disk (double-click, or
send it to someone):

    ~/venvs/paroptim/bin/python build.py SETTINGS [DEFINITIONS_DIR] --standalone pyrpyr_explorer.html

It is also published as a claude.ai artifact (private until shared):
https://claude.ai/artifact/9mnc9PDMjUKTpA6nsHKNuh

## On the page (Pyr-Pyr wording)

- **K**: the number of patterns the network must hold.
- **Share of cues**: a pattern counts when at least this share of its 4-cell
  cues recall it (8 of its cells fire).
- **Largest pattern**: 8 means disjoint 8-cell patterns; 12 lets a pattern grow
  to 12 cells and share up to 4 of them, while every pattern keeps 8 cells of
  its own (shared cells can be silenced per pattern by setting weights to 0).
- **Chance**: the probability that one grown network reaches K. 90% is the
  default; on Phase 2 (2026-12-18) this rule expected 22.9 of 24 runs to reach
  4 and 23 did. 50% means "the prediction reaches K".
- **Cheapest means**: fewest pyramidal cells, then fewest days, or the other
  way round.
- **Limits**: restrict any parameter to a range, e.g. a fixed number of days.
- **Build offset**: added to every prediction, for a build that grows
  differently from the one the samples came from.

The chart shows the cheapest network for each K, one line per value of the
definition control marked `line` (here: share of cues). The table lists the
cheapest parameter sets for the chosen K; sets grown in Phase 2 show their
results. *Copy rows* copies the sets as tab-separated rows with a header,
ready to paste into a samples sheet for the labeler, and the page shows the
labeler arguments of the definition. The lower section shows how far to trust
the model: fit, coverage, seed scatter, model error ÷ scatter, and a check of
the chance rule against the Phase 2 runs.

## Build the data

`build.py` fits the settings' random forest once per definition and predicts
the whole grid (under a minute for 8 definitions):

    cd src/models/autoassociative/NetmorphParOptim
    # 1. (Pattern label only) label Phase 0 and the seed replicates under each
    #    definition: about 2.5 min per definition on 24 workers
    ./relabel_definitions.sh
    # 2. Fit and predict; writes ../../../components/paroptim/explorer/data/pyrpyr_recall/
    ~/venvs/paroptim/bin/python ../../../components/paroptim/explorer/build.py \
        pyrpyr_recall.settings.json definitions

Without a definitions folder, `build.py SETTINGS` uses the settings' labeled
sheets as the only definition and the scatter table named by the settings'
`replicates`. Commit the changed `data/` folder.

Files: `data/catalog.json` lists the datasets (`build.py` adds or replaces its
own entry); `data/<name>/index.json` holds levels, words, model checks,
replicate scatter and Phase 2 runs; `data/<name>/<definition>.bin.gz` holds,
per grid point, the prediction and then the trees' SD, one byte each (value =
byte × `pred_step` or `sd_step`, 1/254 of the range), gzip; 255 marks an
infeasible point. The grid order is row-major over the parameter levels (first
parameter slowest), which `build.py` checks.

What a definition can change without new simulations: anything the labeler
computes from the stored Netmorph output (for the pattern label: largest
pattern, share of cues, cue size, recall size, synapse threshold). Add a
definition by adding a loop value to `relabel_definitions.sh` (or one
`relabel_patterns.py -recall` call), then rerun `build.py`.

## Add a pathway or a model

Nothing in the page is specific to a pathway: it takes its words from the
`explorer` block of the settings file, and plain defaults work without one.
Tested on 2026-12-18 with three datasets: Pyr-Pyr `recall_patterns` (8
definitions), Pyr-Pyr `usable_conns2` (one definition, counts in the
thousands) and the mushroom body's `usable_PNKC` and `frac_drivable` (another model,
438,750 grid points, no replicates yet; `frac_drivable` is a share, not a
count). The mushroom body's settings are on the `Drosophilla_example` branch.

1. Write the paroptim settings file of the pathway (`../README.md`): parameters,
   `target`, `labeled`, `parspace`, `feasibility`, `requirement.cost`,
   `replicates` once the seed replicates exist.
2. Add an `explorer` block (all keys optional):

   | Key | Meaning | Pyr-Pyr value |
   | --- | --- | --- |
   | `title`, `subtitle`, `search` | page title, line under it, search text | "Pyr-Pyr requirement explorer", ... |
   | `unit` | the label's unit, singular and plural | `["pattern", "patterns"]` |
   | `k_label`, `k_axis` | K control label; chart axis title | "Patterns the network must hold (K)" |
   | `goal` | `{k}` and `{unit}` filled in | "a grown network holds {k} {unit}" |
   | `label_name` | what the label is, in a sentence | "pattern count" |
   | `k_step`, `k_max`, `k_default` | K's step, range and start (defaults from the labels) | 1, 16, 4 |
   | `names` | column headers per parameter | `{"pyramidal": "Pyramidal", ...}` |
   | `phrases`, `axis_names` | a value in words; a parameter in the chart and the cost menu | `{"pyramidal": "{v} pyramidal cells"}`, `{"pyramidal": "pyramidal cells"}` |
   | `cost_options` | orders of "cheapest" offered | `[["pyramidal","days"], ["days","pyramidal"]]` |
   | `axes` | one control per field of the label definitions: `key`, `legend`, `percent`, `option`/`options`, `short`/`shorts`, `line`/`lines`, `hints` (`{v}` is the value; the plural maps give exact words per value) | cue share (drawn as lines) and largest pattern |
   | `default_definition` | the definition the page opens with | `{"max_size": 12, "cue_fraction": 0.5}` |
   | `describer` | built-in describer of a definition (`build.py` DESCRIBERS) | `"recall_patterns"` |
   | `labeler_flags` | labeler flag → definition field, for the command shown and for matching Phase 2 runs | `{"-CUEFRACTION": "cue_fraction", ...}` |
   | `fixed_text`, `offset_hint`, `label_text` | notes on the page | |

   Without `axes`, every definition field that varies gets a control.
   An integer label (a count) reaches K when it lands above K − ½; any other
   label when it reaches K.
3. Run `build.py` and commit `data/`. Several settings files fill one
   catalog, so one page serves every pathway; use `--out` for a separate one.

For a new kind of label, add a describer to `DESCRIBERS` in `build.py` (plain
words for a definition), or let the default list the definition's fields.
