# Legacy

Marianna Gabrielyan's notebooks and the Phase 0 script, kept for history. The
scripts in [src/components/paroptim](../../../../components/paroptim/README.md)
replace them, with this example's settings in `../*.settings.json`:

| Here | Replaced by |
| --- | --- |
| `Phase0_Netmorph_ParSpace.py` / `.ipynb` | `sample.py` (reproduces the same 700 samples) |
| `Phase1_Optim.ipynb` | `analyze.py`, `select_samples.py` |
| `Phase2_Optim.ipynb` | `analyze.py`, `explain.py`, `recommend.py` |
| `Generate_DiCE_Counterfactuals.ipynb` | `recommend.py` (`--dice` for DiCE itself) |
| `Phase1_Netmorph_ParOptim.ipynb` | an older Phase 1; its grid uses a PCA model and typed-in ranges |

They read their data files from the current directory, so run them from
`NetmorphParOptim/` if at all. Known problem: the deduplication in
`Phase1_Optim.ipynb` (`concat(..., keys=...).drop_duplicates()` then `.drop('t2')`)
does not remove samples already simulated.
