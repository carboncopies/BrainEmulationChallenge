# Autoassociative memory test example

This is an example of a simple autoassociative network.
It's main purpose to is to provide example data for use by the Data Science subgroup
in developing functional metrics to compare a virtual ground-truth with an attempted
emulation thereof from generated data.

## Recording how a pattern is learned

`LIFtest.py -Autoassociative` builds a small network of LIFC neurons: 8 principal neurons for each
pattern and 3 interneurons, all connected. It saves the network as a model, and records it while
it learns. Half of a pattern is cued before any encoding, and again after each round of encoding:

```
./LIFtest.py -Host pve.braingenix.org -Autoassociative -STDP
./LIFtest.py -Host pve.braingenix.org -Autoassociative -STDP -Reload    # record the saved model again
```

- STDP is on during encoding and off during the cues. `-CueSTDP` leaves it on.
- With one pattern, recall begins at round 18 and is complete from round 19. The default is 30
  rounds (`-Rounds`).
- With `-Patterns 2`, recall begins at round 14, but from round 15 a cue also activates the other
  pattern: the connections between the patterns have become strong too.
- The weights are stored at the start and after each round.

The recording is stored in the shared NES storage and its ID is printed. How to get it back and
score it is described under "Recordings" in `../xor_scnm/README.md`.

## Development notes

This model was started by:

- Creating the link to the `BrainGenix` folder just like in `xor_scnm`.
- Copying the file `vbp_common.py` from `xor_scnm`.
- Copying `nesvbp-autoassociative` from the `NetmorphCMake` repository's examples folder.
  This will be the raw initial Netmorph configuration upon which to build this example.

Also copying for subsequent modification:

- `xor_scnm/.gitignore`
- `xor_scnm/Run.sh`
- `xor_scnm/xor_scnm_acquisition_direct.py` to `autoassociative_acquisition.py`
- `xor_scnm/xor_scnm_groundtruth_connectome.py` to `autoassociative_connectome.py`
- `xor_scnm/xor_scnm_groundtruth_reservoir.py` to `autoassociative_reservoir.py`

--

Randal A. Koene, 20250620
