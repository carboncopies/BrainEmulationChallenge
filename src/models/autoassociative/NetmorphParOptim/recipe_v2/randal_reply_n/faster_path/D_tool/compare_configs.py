#!/usr/bin/env python3
"""Directive-level diff: what gen_autonm_labels sends for the E4 sheet row vs the
config arch2netmorph emits from ca3_arch.json. Last assignment wins on both sides.

usage: compare_configs.py MODEL_E4 CA3_CONFIG > diff.txt
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sample_arch as sa  # noqa: E402  (also puts his tool on sys.path)

E4_SHEET = {"days": 25, "pyramidal": 96, "interneuron": 20, "minneuronseparation": 10,
            "shape.radius": 120, "shape.thickness": 30, "dm.weight": 0.9}


def main(e4_path, ca3_path):
    e4_text = sa.gen_autonm_effective(open(e4_path).read(), E4_SHEET, {}, 20240628)
    ca3_text = open(ca3_path).read()
    a, b = sa.parse_directives(e4_text), sa.parse_directives(ca3_text)
    same = [k for k in a if k in b and sa.same_value(a[k], b[k])]
    diff = [k for k in a if k in b and not sa.same_value(a[k], b[k])]
    only_a = [k for k in a if k not in b]
    only_b = [k for k in b if k not in a]
    st_a = {e["name"]: e["status"] for e in sa.netmorph_schema.resolve_text(e4_text)["directives"] if e.get("overridden_by") is None}
    st_b = {e["name"]: e["status"] for e in sa.netmorph_schema.resolve_text(ca3_text)["directives"] if e.get("overridden_by") is None}
    print(f"E4 effective (model_E4 + gen_autonm sheet row {E4_SHEET}, seed 20240628): {len(a)} directives")
    print(f"CA3 emitted ({ca3_path}): {len(b)} directives")
    print(f"identical name and value: {len(same)}")
    print(f"\n== same name, different value ({len(diff)})")
    for k in diff:
        print(f"  {k}: E4={a[k]!r}  CA3={b[k]!r}")
    print(f"\n== only in E4 ({len(only_a)})")
    for k in only_a:
        print(f"  {k}={a[k]}   [schema: {st_a.get(k, '?')}]")
    print(f"\n== only in CA3 ({len(only_b)})")
    for k in only_b:
        print(f"  {k}={b[k]}   [schema: {st_b.get(k, '?')}]")
    print("\n== netmorph_schema status of region-scoped axon branching lines")
    for k in sorted(set(st_a) | set(st_b)):
        if ".all_axons." in k and k.split(".")[0] in ("In", "In_int"):
            print(f"  {k}: E4={st_a.get(k, '-')}  CA3={st_b.get(k, '-')}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
