# Netmorph 3D inspection viewer (mushroom body, first version)

A static site: `index.html`, three.js in `vendor/` (MIT, see
`vendor/three/LICENSE`), and one `data/<sample>.json` per sample, written by
`../netmorph_inspect.py`. The page currently expects samples 212, 613, 546
and 10.

Make the data (on the VM, from `src/models/Drosophilla_model`):

    ./netmorph_inspect.py -samples 212 613 546 10 -out netmorph_inspect_viewer/data

View it: serve this folder over HTTP (browsers block `fetch` from `file://`),
e.g. `python3 -m http.server 8080` here and open http://localhost:8080, or
upload the folder (with `data/`) to any static site host.
