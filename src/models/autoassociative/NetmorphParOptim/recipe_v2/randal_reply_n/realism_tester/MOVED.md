# The realism tester has moved

As of 2026-12-11 the realism tester lives in `src/components/realism_tester/` (same code, plus a quick start in its README),
because it now serves every example, not only the autoassociative one. Run it from there, for example:

    python3 src/components/realism_tester/realism_tester.py --model <Netmorph folder or NES model> --profile ca3_verified --out <folder>

Scripts here that called `realism_tester/realism_tester.py` by relative path need the new path. The history of this folder is in git.
