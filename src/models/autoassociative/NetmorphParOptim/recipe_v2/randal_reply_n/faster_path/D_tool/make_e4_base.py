#!/usr/bin/env python3
"""Turn our CA3 NetMorph model file (model_E4) into a base parameter file for
Swastik's arch2netmorph tool.

His generator emits the simulation context, soma placement, environment and
chemical attractor directives itself and includes a base file for everything
else (growth, synapses, outputs). This script comments out, in a copy of
model_E4, every directive his generator owns (his arch_emit.base_conflicts
rules, imported read-only), plus the environment lines and the region-scoped
`In.*` growth lines, which ca3_arch.json restates. Everything else is kept
verbatim, so growth/synapse parameters stay exactly those of model_E4.

usage: make_e4_base.py MODEL_E4 OUT_BASE
"""
import os
import re
import sys

HIS_TOOL = ("/tmp/claude-1002/-home-johnjose-cos/6da064c3-cb94-4361-9fe2-2448823825e6/"
            "scratchpad/swastik/repo2/Tools/netmorph_arch")
sys.path.insert(0, os.environ.get("NETMORPH_ARCH_TOOL", HIS_TOOL))
sys.dont_write_bytecode = True
import arch_emit  # noqa: E402

STATEMENT = re.compile(r"^\s*([A-Za-z_][\w.]*)\s*=\s*(.*?)\s*;\s*$")
EXTRA_DROP = re.compile(r"^(use_soma_detailing|environment_physics|pia\..*|In\..*)$")


def main(src, dst):
    out = []
    dropped = []
    for line in open(src, encoding="utf-8").read().splitlines():
        m = STATEMENT.match(line)
        if m:
            name = m.group(1)
            owned = name in arch_emit.OWNED_COMMANDS or any(p.match(name) for p in arch_emit.OWNED_PATTERNS)
            if owned or EXTRA_DROP.match(name):
                out.append("# [moved to ca3_arch.json / generated] " + line.strip())
                dropped.append(name)
                continue
        out.append(line.rstrip())
    header = ["# Base parameter set derived from morph_tests/model_E4 by D_tool/make_e4_base.py.",
              "# Directives that arch2netmorph.py generates (or that ca3_arch.json restates) are",
              "# commented out below; all other lines are model_E4 verbatim.", ""]
    with open(dst, "w", encoding="utf-8") as f:
        f.write("\n".join(header + out) + "\n")
    print("wrote %s; commented out %d directives: %s" % (dst, len(dropped), " ".join(dropped)), file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
