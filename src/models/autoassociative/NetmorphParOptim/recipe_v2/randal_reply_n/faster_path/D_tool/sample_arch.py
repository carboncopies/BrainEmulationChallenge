#!/usr/bin/env python3
"""Prototype: architecture JSON (Swastik's netmorph_arch format) + sampling spec
-> N sampled NetMorph configs and/or gen_autonm_labels sample sheets + a nesfarm job file.

    sample_arch.py ARCH.json SPEC.json --out DIR [--mode configs|sheets|both]
                   [--base BASE] [--limits reject|clip|off] [--bio-ranges PATH]

Uses Swastik's arch_model / arch_validate / arch_emit read-only (via sys.path).
Python 3 standard library only; writes .xlsx when openpyxl is importable, else .csv.

SAMPLING SPEC (JSON)
  {"n": 8, "seed": 1, "design": "lhs" | "random",
   "rows_per_sheet": 3,                       # rows per gen_autonm sheet (= one nesfarm job)
   "params": {NAME: {"type": "uniform"|"loguniform", "range": [lo, hi], "integer": bool}
                  | {"type": "choice", "values": [...]}
                  | {"type": "fixed", "value": v}},
   "targets": {"pyramidal": ["In"], ...},     # optional, see below
   "nesfarm": {...}}                          # optional overrides for the job file (see JOB_DEFAULTS)

PARAMETER NAMES
  The 7 sheet parameters  days, pyramidal, interneuron, minneuronseparation,
                          shape.radius, shape.thickness, dm.weight
      days -> sim.days; dm.weight -> chemotaxis.dm_weight (all_axons.axondm.dm_weight);
      pyramidal / interneuron -> the count of the region(s) holding that cell type;
      minneuronseparation / shape.radius / shape.thickness -> every region.
      "targets" restricts any of them to named regions.
  randomseed                         -> sim.randomseed (sheet column 'randomseed')
  sim.<key> / chemotaxis.<key>       -> that key of the architecture JSON
  region.<Region>.<field>            -> a field of one region entry (e.g. region.KC.radius)
  path.<index>.<weight|moderation_base>  -> a field of one pathway (string paths are converted)
  growth:<set key>:<family>:<param>  -> the architecture's 'growth' block (growth_models.py, new branch),
                                        e.g. growth:all_pyramidal_axons:branching:B_inf
                                        or growth:In.all_pyramidal_axons:tsbm:S  (family: direction|branching|tsbm)
  anything else                      -> a raw NetMorph directive '<name>=<value>;' appended last
                                        (e.g. D_synmax.pyramidal.pyramidal, soma_attraction_weight)

OUTPUTS (in --out)
  samples.json / samples.csv   every sample: values, status (ok / rejected + reason), clips, warnings
  configs/s0000.netmorph ...   (configs mode) full self-contained NetMorph config per sample
  sheets/modelfile.netmorph    (sheets mode) nominal config used as gen_autonm -modelfile
  sheets/sheet_000.xlsx ...    (sheets mode) gen_autonm sample sheets; columns = 7 sheet params,
                               arm, randomseed, nm.<directive> (only directives that differ from what
                               gen_autonm would send, so the effective config equals the sampled one)
  sheets/effective/s0000.netmorph  what gen_autonm would send to NES for that row (self-check)
  jobs_nesfarm.json            one nesfarm job per sheet (3 slots each)

HARD LIMITS (bio_ranges.json, 'severity': 'hard')
  Checked on the 7 sheet values (after rounding) and on every D_synmax.<pre>.<post> in the final
  config (including values that come from the base file). --limits reject drops the sample,
  clip clamps the value (for D_synmax from the base it appends a clamped override), off only reports.
"""
from __future__ import annotations

import argparse
import copy
import csv
import json
import math
import os
import random
import re
import sys

HIS_TOOL = ("/tmp/claude-1002/-home-johnjose-cos/6da064c3-cb94-4361-9fe2-2448823825e6/"
            "scratchpad/swastik/repo2/Tools/netmorph_arch")  # branch rkoene-20261104-schema-tree, 5ba1ebf
TOOL_DIR = os.environ.get("NETMORPH_ARCH_TOOL", HIS_TOOL)
sys.dont_write_bytecode = True  # never write __pycache__ into his (read-only) clone
sys.path.insert(0, TOOL_DIR)
import arch2netmorph  # noqa: E402
import arch_emit  # noqa: E402
import arch_model  # noqa: E402
import arch_validate  # noqa: E402
import growth_models  # noqa: E402,F401  (used through arch_model's 'growth' block)
import netmorph_schema  # noqa: E402

BIO_RANGES_CANDIDATES = [
    "/home/johnjose/cos/netmorph_work/bec/src/models/autoassociative/NetmorphParOptim/bio_ranges.json",
]
SHEET7 = ["days", "pyramidal", "interneuron", "minneuronseparation", "shape.radius", "shape.thickness", "dm.weight"]
SHEET_INT = {"days", "pyramidal", "interneuron", "minneuronseparation", "shape.radius", "shape.thickness", "randomseed"}
GEN_AUTONM_REGION = "In"  # gen_autonm_labels.py hard-codes region 'In' (sheet directives and labeller method 1)

# nesfarm job defaults (see multi_instance/README.md and examples/jobs_gen_autonm.json)
JOB_DEFAULTS = {
    "generator": "/home/johnjose/cos/netmorph_work/recipe_v2/randal_reply_n/morph_tests/gen_autonm_labels_mt.py",
    "python": "/home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python",
    "pythonpath": "/home/johnjose/BrainGenix/BrainEmulationChallenge/PythonClient:"
                  "/home/johnjose/BrainGenix/wt/bec-netmorph/src/models/autoassociative:"
                  "/home/johnjose/BrainGenix/wt/bec-netmorph/src/components:"
                  "/home/johnjose/cos/netmorph_work/extra",
    "batchlimit": 3,
    "fallback_seed": 20240628,
    "timeout_s": 86400,
}


# ----------------------------------------------------------------------------- NetMorph text
def parse_directives(text: str) -> dict:
    """name -> value, last one wins; mirrors Command_Line_Parameters (comments stripped line-wise)."""
    stripped = re.sub(r"^[ \t]*#[^\n]*$", "", text, flags=re.MULTILINE)
    stripped = re.sub(r"^[ \t]*//[^\n]*$", "", stripped, flags=re.MULTILINE)
    stripped = re.sub(r"/\*.*?\*/", "", stripped, flags=re.DOTALL)
    out = {}
    for stmt in stripped.split(";")[:-1]:
        if "=" not in stmt:
            continue
        name, value = stmt.split("=", 1)
        name = name.strip()
        if name:
            out[name] = value.strip()
    return out


def same_value(a, b) -> bool:
    if a == b:
        return True
    try:
        return math.isclose(float(a), float(b), rel_tol=1e-12, abs_tol=0.0)
    except (TypeError, ValueError):
        return str(a).lower() == str(b).lower()


def fmt(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    return arch_emit.number(v) if isinstance(v, (int, float)) else str(v)


# ----------------------------------------------------------------------------- sampling
def sample_unit(n: int, k: int, design: str, rng: random.Random) -> list[list[float]]:
    """n x k matrix of U(0,1) draws; 'lhs' = one draw per stratum per column, columns shuffled."""
    if design == "random":
        return [[rng.random() for _ in range(k)] for _ in range(n)]
    if design != "lhs":
        raise SystemExit(f"error: design must be 'random' or 'lhs', got {design!r}")
    cols = []
    for _ in range(k):
        strata = [(i + rng.random()) / n for i in range(n)]
        rng.shuffle(strata)
        cols.append(strata)
    return [[cols[j][i] for j in range(k)] for i in range(n)]


def transform(spec: dict, u: float, name: str):
    t = spec.get("type")
    if t == "fixed":
        return spec["value"]
    if t == "choice":
        vals = spec["values"]
        return vals[min(int(u * len(vals)), len(vals) - 1)]
    lo, hi = spec["range"]
    if t == "uniform":
        v = lo + u * (hi - lo)
    elif t == "loguniform":
        if lo <= 0 or hi <= 0:
            raise SystemExit(f"error: {name}: loguniform needs a positive range")
        v = math.exp(math.log(lo) + u * (math.log(hi) - math.log(lo)))
    else:
        raise SystemExit(f"error: {name}: unknown type {t!r}")
    if spec.get("integer", name in SHEET_INT):
        v = int(round(v))
    return v


# ----------------------------------------------------------------------------- hard limits
def load_limits(path: str | None):
    cands = [path] if path else BIO_RANGES_CANDIDATES
    for p in cands:
        if p and os.path.isfile(p):
            cfg = json.load(open(p))
            hard = {k: v for k, v in cfg.get("parameters", {}).items() if v.get("severity") == "hard"}
            return p, hard
    return None, {}


def check_value(name, v, limits):
    lim = limits.get(name)
    if lim is None:
        return None
    vv = round(float(v), 1) if name == "dm.weight" else float(v)  # gen_autonm sends dm.weight as %.1f
    if vv < lim["min"] - 1e-9 or vv > lim["max"] + 1e-9:
        return lim
    return None


# ----------------------------------------------------------------------------- arch editing
def regions_with(raw: dict, cell_type: str) -> list[str]:
    return [str(r.get("region") or r.get("name")) for r in raw["regions"] if r.get(cell_type, 0)]


def region_entry(raw: dict, name: str) -> dict:
    for r in raw["regions"]:
        if str(r.get("region") or r.get("name")) == name:
            return r
    raise SystemExit(f"error: no region named {name!r} in the architecture")


def nominal_sheet_values(raw: dict, arch) -> dict:
    """The 7 sheet values implied by an (unsampled) architecture."""
    first = next((s for s in arch.subregions if s.cell_type == "pyramidal"), arch.subregions[0])
    return {
        "days": arch.sim.get("days"),
        "pyramidal": sum(s.count for s in arch.subregions if s.cell_type == "pyramidal"),
        "interneuron": sum(s.count for s in arch.subregions if s.cell_type == "interneuron"),
        "minneuronseparation": first.minneuronseparation,
        "shape.radius": first.extents.get("radius"),
        "shape.thickness": first.extents.get("thickness"),
        "dm.weight": arch.chemotaxis.get("dm_weight"),
    }


def apply_params(raw0: dict, values: dict, targets: dict) -> tuple[dict, list[str]]:
    """Return a modified copy of the architecture dict and the raw directives to append."""
    raw = copy.deepcopy(raw0)
    raw.setdefault("sim", {})
    raw.setdefault("chemotaxis", {})
    extra: list[str] = []
    for name, v in values.items():
        if name == "days":
            raw["sim"]["days"] = v
        elif name == "randomseed":
            raw["sim"]["randomseed"] = v
        elif name == "dm.weight":
            raw["chemotaxis"]["dm_weight"] = v
        elif name in ("pyramidal", "interneuron"):
            regs = targets.get(name) or regions_with(raw, name)
            if len(regs) != 1 and not targets.get(name):
                raise SystemExit(f"error: '{name}' would set {len(regs)} regions {regs}; give 'targets': {{'{name}': [...]}}")
            for r in regs:
                region_entry(raw, r)[name] = int(v)
        elif name in ("minneuronseparation", "shape.radius", "shape.thickness"):
            key = name.split(".")[-1]
            regs = targets.get(name) or [str(r.get("region") or r.get("name")) for r in raw["regions"]]
            for r in regs:
                region_entry(raw, r)[key] = v
        elif name.startswith("sim."):
            raw["sim"][name[4:]] = v
        elif name.startswith("chemotaxis."):
            raw["chemotaxis"][name[11:]] = v
        elif name.startswith("region."):
            _, reg, field = name.split(".", 2)
            region_entry(raw, reg)[field] = v
        elif name.startswith("growth:"):
            _, key, family, param = name.split(":", 3)
            raw.setdefault("growth", {}).setdefault(key, {}).setdefault(family, {})[param] = v
        elif name.startswith("path."):
            _, idx, field = name.split(".", 2)
            paths = raw.setdefault("paths", [])
            p = paths[int(idx)]
            if isinstance(p, str):
                hops = [h.strip() for h in p.split("->")]
                if len(hops) != 2:
                    raise SystemExit(f"error: {name}: chain paths cannot take per-path fields")
                p = {"from": hops[0], "to": hops[1]}
                paths[int(idx)] = p
            p[field] = v
        else:
            extra.append(f"{name}={fmt(v)};")
    if extra:
        raw["extra_config"] = list(raw.get("extra_config") or []) + ["# sampled by sample_arch.py"] + extra
    return raw, extra


def build(raw: dict, base_path: str):
    """Parse + validate + emit with Swastik's modules. Returns (arch, report, text)."""
    arch = arch_model.from_dict(raw, default_name=raw.get("name", "architecture"))
    report = arch_validate.validate(arch)
    base_text = open(base_path, encoding="utf-8").read()
    text = arch_emit.emit(arch, base_path, command="sample_arch.py", base_text=base_text) if report.ok else ""
    return arch, report, text


# ----------------------------------------------------------------------------- gen_autonm emulation
def gen_autonm_effective(modeltext: str, sheet: dict, nm: dict, seed) -> str:
    """Text gen_autonm_labels_mt.get_sample_modelcontent() would send (defaults -EMBEDMULTIPLE 2 etc.)."""
    t = modeltext
    t += "\n    In.pyramidal=%d;\n    In.interneuron=%d;\n    " % (32, 16)  # ARCHITECTURE_MODIFY
    t += "\n    days=%d;\n    " % int(sheet["days"])
    t += "\n    In.pyramidal=%d;\n    " % int(sheet["pyramidal"])
    t += "\n    In.interneuron=%d;\n    " % int(sheet["interneuron"])
    t += "\n    In.minneuronseparation=%d;\n    " % int(sheet["minneuronseparation"])
    t += "\n    In.shape.radius=%d;\n    " % int(sheet["shape.radius"])
    t += "\n    In.shape.thickness=%d;\n    " % int(sheet["shape.thickness"])
    t += "\n    all_axons.axondm.dm_weight=%.1f;\n    " % float(sheet["dm.weight"])
    t += "".join("%s=%s;\n" % (k, v) for k, v in nm.items())
    t += "\n    randomseed=%d;\n    " % int(seed)
    return t


def nm_columns(desired: dict, sent_without_nm: dict, region_names: list[str]) -> tuple[dict, list[str]]:
    """Directives to put in nm.* columns so that (sent + nm) == desired. Returns (nm, problems)."""
    nm, problems = {}, []
    for k, v in desired.items():
        if k == "randomseed":
            continue  # own column
        if k not in sent_without_nm or not same_value(sent_without_nm[k], v):
            nm[k] = v
    for k in sent_without_nm:
        if k in desired or k == "randomseed":
            continue
        # gen_autonm injects In.<x>; if desired never sets it we must neutralise it
        if k.startswith("In.") and "In" not in region_names:
            pass  # region In not declared: NetMorph never looks the name up
        elif re.match(r"^In\.(pyramidal|interneuron|principal|multipolar|bipolar)$", k):
            nm[k] = "0"
        else:
            problems.append(f"gen_autonm sets '{k}' but the sampled config does not; cannot unset it")
    return nm, problems


# ----------------------------------------------------------------------------- output helpers
def write_table(path_stem: str, header: list[str], rows: list[list]) -> str:
    try:
        import openpyxl  # noqa: F401
        from openpyxl import Workbook
        wb = Workbook()
        ws = wb.active
        ws.append(header)
        for r in rows:
            ws.append(r)
        wb.save(path_stem + ".xlsx")
        return path_stem + ".xlsx"
    except ImportError:
        with open(path_stem + ".csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(header)
            w.writerows(rows)
        return path_stem + ".csv"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("architecture")
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mode", choices=["configs", "sheets", "both"], default="both")
    ap.add_argument("--base", help="base parameter file (default: the architecture's 'base', else his nesvbp-base)")
    ap.add_argument("--limits", choices=["reject", "clip", "off"], default="reject")
    ap.add_argument("--bio-ranges", default=None)
    args = ap.parse_args(argv)

    raw0 = json.load(open(args.architecture))
    spec = json.load(open(args.spec))
    base_path = arch2netmorph.resolve_base(args.base or raw0.get("base") or arch2netmorph.DEFAULT_BASE)
    n, seed, design = int(spec.get("n", 8)), int(spec.get("seed", 0)), spec.get("design", "lhs")
    params = spec.get("params", {})
    targets = spec.get("targets", {})
    limits_path, limits = load_limits(args.bio_ranges)
    os.makedirs(args.out, exist_ok=True)
    log = []

    def say(msg):
        log.append(msg)
        print(msg, file=sys.stderr)

    say(f"architecture {args.architecture}; base {base_path}; n={n} seed={seed} design={design}")
    say(f"hard limits: {limits_path or 'NOT FOUND (no checks)'}; mode --limits {args.limits}")

    # nominal build (also checks the unsampled architecture)
    arch0, rep0, text0 = build(raw0, base_path)
    if not rep0.ok:
        for e in rep0.errors:
            say("error (nominal): " + e)
        return 1
    nominal7 = nominal_sheet_values(raw0, arch0)

    # range pre-check against hard limits
    for name, ps in params.items():
        lim = limits.get(name)
        if lim and ps.get("type") in ("uniform", "loguniform"):
            lo, hi = ps["range"]
            if lo < lim["min"] or hi > lim["max"]:
                say(f"note: spec range {name} {ps['range']} exceeds hard limits [{lim['min']}, {lim['max']}]")

    # draw
    rng = random.Random(seed)
    names = list(params)
    U = sample_unit(n, len(names), design, rng)
    samples = []
    for i in range(n):
        vals = {nm_: transform(params[nm_], U[i][j], nm_) for j, nm_ in enumerate(names)}
        if "randomseed" not in vals:
            vals["randomseed"] = rng.randrange(1, 2**31 - 1)
        s = {"id": f"s{i:04d}", "values": vals, "status": "ok", "clipped": [], "reasons": [], "warnings": []}
        # 7 sheet values for this sample (sampled, else nominal) and their hard limits
        sheet = dict(nominal7)
        sheet.update({k: v for k, v in vals.items() if k in SHEET7})
        for k in SHEET7:
            lim = check_value(k, sheet[k], limits)
            if lim:
                msg = f"{k}={sheet[k]} outside hard limits [{lim['min']}, {lim['max']}]"
                if args.limits == "clip":
                    sheet[k] = min(max(sheet[k], lim["min"]), lim["max"])
                    if k in vals:
                        vals[k] = sheet[k]
                    s["clipped"].append(msg)
                elif args.limits == "reject":
                    s["status"] = "rejected"
                    s["reasons"].append(msg)
                else:
                    s["warnings"].append("hard-limit: " + msg)
        for k, v in vals.items():  # sampled raw directives with hard limits (D_synmax.*)
            if k not in SHEET7:
                lim = check_value(k, v, limits)
                if lim:
                    msg = f"{k}={v} outside hard limits [{lim['min']}, {lim['max']}]"
                    if args.limits == "clip":
                        vals[k] = min(max(float(v), lim["min"]), lim["max"])
                        s["clipped"].append(msg)
                    elif args.limits == "reject":
                        s["status"] = "rejected"
                        s["reasons"].append(msg)
                    else:
                        s["warnings"].append("hard-limit: " + msg)
        s["sheet"] = sheet
        samples.append(s)

    # build each sample with his model / validator / emitter
    cfg_dir = os.path.join(args.out, "configs")
    for s in samples:
        if s["status"] != "ok":
            continue
        try:
            raw, _ = apply_params(raw0, s["values"], targets)
            arch, rep, text = build(raw, base_path)
        except (arch_model.ArchError, KeyError, ValueError) as exc:
            s["status"], s["reasons"] = "rejected", s["reasons"] + [f"architecture error: {exc}"]
            continue
        s["warnings"] += rep.warnings
        if not rep.ok:
            s["status"], s["reasons"] = "rejected", s["reasons"] + rep.errors
            continue
        # D_synmax from the base / final config vs hard limits
        d = parse_directives(text)
        over = []
        for k, v in d.items():
            if k.startswith("D_synmax."):
                lim = check_value(k, v, limits)
                if lim:
                    over.append((k, v, lim))
        for k, v, lim in over:
            msg = f"final config {k}={v} outside hard limits [{lim['min']}, {lim['max']}]"
            if args.limits == "clip":
                text += f"# clamped by sample_arch.py (hard limit)\n{k}={fmt(min(max(float(v), lim['min']), lim['max']))};\n"
                s["clipped"].append(msg)
            elif args.limits == "reject":
                s["status"] = "rejected"
                s["reasons"].append(msg)
            else:
                s["warnings"].append("hard-limit: " + msg)
        if s["status"] != "ok":
            continue
        s["_text"] = text
        s["_regions"] = arch.region_names
        if args.mode in ("configs", "both"):
            os.makedirs(cfg_dir, exist_ok=True)
            p = os.path.join(cfg_dir, s["id"] + ".netmorph")
            open(p, "w").write(text)
            s["config"] = p

    ok = [s for s in samples if s["status"] == "ok"]

    # Which varied directives does any neuron actually read? (netmorph_schema, new branch: covers
    # direction / branching / TSBM / L0; everything else is reported as 'other' = not modelled.)
    nominal_d = parse_directives(text0)
    varied: dict[str, str] = {}
    for s in ok:
        d = parse_directives(s["_text"])
        changed = {k for k in d if k not in nominal_d or not same_value(d[k], nominal_d[k])}
        changed.discard("randomseed")
        if not changed:
            continue
        status = {e["name"]: e["status"] for e in netmorph_schema.resolve_text(s["_text"])["directives"]
                  if e.get("overridden_by") is None}
        for k in changed:
            st = status.get(k, "not found")
            if varied.get(k) in (None, "unread"):
                varied[k] = st
        s["varied_directives"] = sorted(changed)
    for k, st in sorted(varied.items()):
        tag = "DEAD (no neuron reads it)" if st == "unread" else st
        say(f"schema: varied directive {k}: {tag}")
    say(f"{len(ok)}/{n} samples ok, {n - len(ok)} rejected, "
        f"{sum(1 for s in samples if s['clipped'])} with clipped values")

    # sheets
    jobs = []
    if args.mode in ("sheets", "both") and ok:
        sh_dir = os.path.join(args.out, "sheets")
        eff_dir = os.path.join(sh_dir, "effective")
        os.makedirs(eff_dir, exist_ok=True)
        if GEN_AUTONM_REGION not in arch0.region_names:
            say(f"WARNING: no region named '{GEN_AUTONM_REGION}'. gen_autonm_labels writes In.* directives "
                "(ignored by NetMorph here, everything is carried by nm.* columns) and its labeller "
                "usable_connections_method1 reads Regions['In'] and will raise KeyError: sheets will NOT run "
                "through gen_autonm_labels unmodified.")
        modelfile = os.path.join(sh_dir, "modelfile.netmorph")
        open(modelfile, "w").write(text0)
        rows_per = int(spec.get("rows_per_sheet", 3))
        nm_keys_all: list[str] = []
        per_row = []
        for s in ok:
            desired = parse_directives(s["_text"])
            sent = parse_directives(gen_autonm_effective(text0, s["sheet"], {}, s["values"]["randomseed"]))
            nm, problems = nm_columns(desired, sent, s["_regions"])
            eff_text = gen_autonm_effective(text0, s["sheet"], nm, s["values"]["randomseed"])
            eff = parse_directives(eff_text)
            mismatch = [k for k in set(desired) | set(eff)
                        if k not in ("randomseed",) and not (k in desired and k in eff and same_value(desired[k], eff[k]))
                        and not (k.startswith("In.") and GEN_AUTONM_REGION not in s["_regions"])
                        and not (k not in desired and re.match(r"^In\.(pyramidal|interneuron|principal|multipolar|bipolar)$", k)
                                 and same_value(eff.get(k), 0))]  # explicit 0 == unset count
            if not same_value(eff.get("randomseed"), desired.get("randomseed")):
                mismatch.append("randomseed")
            s["nm"] = nm
            s["sheet_problems"] = problems + ([f"effective != sampled for {sorted(mismatch)}"] if mismatch else [])
            open(os.path.join(eff_dir, s["id"] + ".netmorph"), "w").write(eff_text)
            for k in nm:
                if k not in nm_keys_all:
                    nm_keys_all.append(k)
            per_row.append(s)
        header = SHEET7 + ["arm", "randomseed"] + ["nm." + k for k in nm_keys_all]
        defaults = dict(JOB_DEFAULTS)
        defaults.update(spec.get("nesfarm", {}))
        for j in range(0, len(per_row), rows_per):
            chunk = per_row[j:j + rows_per]
            rows = []
            for s in chunk:
                sh = s["sheet"]
                r = [int(sh[k]) if k in SHEET_INT else round(float(sh[k]), 1) for k in SHEET7]
                r += [s["id"], int(s["values"]["randomseed"])]
                r += [str(s["nm"][k]) if k in s["nm"] else None for k in nm_keys_all]
                rows.append(r)
            path = write_table(os.path.join(sh_dir, f"sheet_{j // rows_per:03d}"), header, rows)
            for s in chunk:
                s["sheet_file"] = path
            name = f"grow_{j // rows_per:03d}"
            jobs.append({
                "name": name,
                "cmd": [defaults["python"], defaults["generator"], "-excel", os.path.abspath(path),
                        "-out", "{job_dir}/out.xlsx", "-modelfile", os.path.abspath(modelfile), "-modelname", "{tag}-{name}-",
                        "-deleteresident", "-batchlimit", str(defaults["batchlimit"]), "-vizdir", "{job_dir}/viz",
                        "-randomseed", str(defaults["fallback_seed"]), "-Port", "{port}"],
            })
        jobfile = {
            "_comment": "Generated by D_tool/sample_arch.py. One gen_autonm_labels_mt.py batch per sheet; "
                        "-batchlimit 3 so each job takes 3 slots; stdin answers the final 'compare?' prompt. "
                        "The per-row 'randomseed' and 'nm.*' columns need the morph_tests copy of the generator.",
            "defaults": {"slots": 3, "stdin": "n\n", "cwd": "{job_dir}", "timeout_s": defaults["timeout_s"],
                         "env": {"PYTHONPATH": defaults["pythonpath"]}},
            "jobs": jobs,
        }
        json.dump(jobfile, open(os.path.join(args.out, "jobs_nesfarm.json"), "w"), indent=1)
        bad = [s["id"] for s in per_row if s["sheet_problems"]]
        say(f"sheets: {len(jobs)} sheet(s), {len(nm_keys_all)} nm.* column(s): {nm_keys_all}; "
            f"self-check (effective gen_autonm config == sampled config): "
            f"{'OK for all rows' if not bad else 'FAILED for ' + ', '.join(bad)}")

    # summary
    out = []
    for s in samples:
        out.append({k: v for k, v in s.items() if not k.startswith("_")})
    json.dump({"architecture": args.architecture, "his_tool": TOOL_DIR,
               "varied_directive_schema_status": varied, "spec": spec, "base": base_path, "limits_file": limits_path,
               "limits_mode": args.limits, "log": log, "samples": out},
              open(os.path.join(args.out, "samples.json"), "w"), indent=1, default=str)
    with open(os.path.join(args.out, "samples.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "status"] + names + (["randomseed"] if "randomseed" not in names else [])
                   + ["clipped", "reasons", "n_warnings", "sheet_file"])
        for s in samples:
            w.writerow([s["id"], s["status"]] + [s["values"].get(k) for k in names]
                       + ([s["values"]["randomseed"]] if "randomseed" not in names else [])
                       + ["; ".join(s["clipped"]), "; ".join(s["reasons"]), len(s["warnings"]), s.get("sheet_file", "")])
    return 0


if __name__ == "__main__":
    sys.exit(main())
