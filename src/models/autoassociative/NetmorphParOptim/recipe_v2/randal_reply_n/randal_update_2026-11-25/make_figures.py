"""Figures for the Randal progress update (2026-11-25).

All numbers are transcribed from the result files named in each section (no new runs).
Run: /home/johnjose/BrainGenix/BrainEmulationChallenge/venv/bin/python make_figures.py
Writes <name>_light.png and <name>_dark.png for every figure into this folder.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = os.path.dirname(os.path.abspath(__file__))

THEMES = {
    "light": dict(surface="#ffffff", text="#191919", text2="#666666", grid="#e6e6e6",
                  band="#e9e9e9", s1="#257de0", s2="#f47230", s3="#00b894",
                  good="#008a17", bad="#d03b3b",
                  ramp=["#84b9f3", "#519ced", "#2370cd", "#0f4a96"],
                  heat=["#f4f4f4", "#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"],
                  box="#f6f6f6", boxedge="#bdbdbd"),
    "dark": dict(surface="#191919", text="#efefef", text2="#9c9c9c", grid="#303030",
                 band="#2e2e2e", s1="#338ced", s2="#e76624", s3="#00a888",
                 good="#0aac23", bad="#eb6263",
                 ramp=["#cce3fd", "#84b9f3", "#338ced", "#1b64be"],
                 heat=["#242424", "#0e3d7e", "#1757ac", "#2370cd", "#519ced", "#9dc8f7"],
                 box="#232323", boxedge="#4a4a4a"),
}

CELLS = {"x1": 116, "x1.5": 174, "x2": 232, "x3": 348}
SIZES = ["x1", "x1.5", "x2", "x3"]
MAX_CELLS = 537  # R200/T50 at this density (morph_tests2 README)

# ---------------- morph_tests2/results_tables.md (per seed 66666, 77777, 88888) ----------------
P_PP = {  # Pyr->Pyr connection probability
    0.9: {"x1": [0.354, 0.293, 0.256], "x1.5": [0.225, 0.195, 0.259], "x2": [0.186, 0.16, 0.187], "x3": [0.154, 0.163, 0.167]},
    0.2: {"x1": [0.317, 0.273, 0.265], "x1.5": [0.223, 0.217, 0.241], "x2": [0.191, 0.18, 0.192], "x3": [0.158, 0.155, 0.158]},
    0.1: {"x1": [0.236, 0.198, 0.207], "x1.5": [0.174, 0.182, 0.191], "x2": [0.17, 0.155, 0.159], "x3": [0.136, 0.136, 0.136]},
}
SPP_IP = {  # Int->Pyr synapses per connected pair
    0.9: {"x1": [4.27, 4.95, 3.77], "x1.5": [4.34, 3.48, 3.29], "x2": [4.15, 3.59, 3.27], "x3": [3.0, 3.07, 3.0]},
    0.2: {"x1": [2.24, 2.31, 1.97], "x1.5": [2.08, 1.85, 1.95], "x2": [2.0, 2.01, 1.85], "x3": [1.81, 1.88, 1.74]},
    0.1: {"x1": [1.84, 1.8, 1.53], "x1.5": [1.67, 1.54, 1.69], "x2": [1.6, 1.78, 1.58], "x3": [1.57, 1.56, 1.56]},
}
BALL = {  # axon ball index, all axons (median of 3 seeds)
    0.9: {"x1": 3209, "x1.5": 2691, "x2": 1742, "x3": 1721},
    0.2: {"x1": 21, "x1.5": 31.7, "x2": 55.7, "x3": 94.8},
    0.1: {"x1": 5.13, "x1.5": 6.34, "x2": 7.8, "x3": 10.8},
}
REACH = {  # interneuron axon max reach, um (median of 3 seeds)
    0.9: {"x1": 131, "x1.5": 161, "x2": 174, "x3": 196},
    0.2: {"x1": 250, "x1.5": 272, "x2": 285, "x3": 297},
    0.1: {"x1": 362, "x1.5": 376, "x2": 378, "x3": 399},
}
# morph_tests (x1 only, 4 seeds): dm 0.5 arm A05
A05 = dict(ball=772, reach=162)

# growth cost (morph_tests2 results_tables.md)
GROW_S = {"x1": [2718, 3045, 4343, 2493, 2945, 2910, 2157, 2548, 2126],
          "x1.5": [5922, 5821, 6074, 5494, 5778, 5354, 6816, 6787, 6296],
          "x2": [13904, 13663, 13763, 17120, 17113, 16908, 10359, 10604, 10721],
          "x3": [29088, 28079, 27665, 24950, 24893, 28258, 27634, 27710, 27810]}
RSS_AFTER = {"x1.5": [2.51, 2.29, 2.57], "x2": [3.30, 3.19, 3.26], "x3": [4.91, 5.10, 5.14]}
RSS_PEAK = {"x2": [3.8, 3.8, 4.8], "x3": [7.3, 7.2, 5.9]}

DM_STYLE = {0.9: ("s2", "dm 0.9 (E4 baseline)"), 0.2: ("s3", "dm 0.2"), 0.1: ("s1", "dm 0.1")}


def setup(th):
    plt.rcParams.update({
        "figure.facecolor": th["surface"], "axes.facecolor": th["surface"],
        "savefig.facecolor": th["surface"], "text.color": th["text"],
        "axes.labelcolor": th["text"], "axes.edgecolor": th["text2"],
        "xtick.color": th["text2"], "ytick.color": th["text2"],
        "axes.grid": True, "grid.color": th["grid"], "grid.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "font.size": 10.5, "axes.titlesize": 12, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "legend.frameon": False, "lines.linewidth": 2,
    })


def save(fig, name, mode):
    fig.savefig(os.path.join(OUT, f"{name}_{mode}.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)


def powerfit(x, y):
    b, a = np.polyfit(np.log(x), np.log(y), 1)
    return np.exp(a), b


# ---------------------------------------------------------------- (a)
def fig_a(th, mode):
    fig, ax = plt.subplots(figsize=(8.2, 5.0))
    ax.axhspan(0.009, 0.10, color=th["band"], zorder=0, lw=0)
    ax.text(125, 0.088, "Literature band 0.9–10%\n(0.92% rat slice; 8.9% mouse slice; 10% model parameter)",
            fontsize=9, color=th["text2"], va="top")
    ax.axvline(MAX_CELLS, color=th["text2"], ls=":", lw=1.2)
    ax.text(MAX_CELLS + 8, 0.385, "largest disc within\ncurrent hard limits\n(R 200 µm, T 50 µm)",
            fontsize=8.5, color=th["text2"], va="top")
    xs = np.array([CELLS[s] for s in SIZES])
    for dm in (0.9, 0.2, 0.1):
        key, lab = DM_STYLE[dm]
        c = th[key]
        med = np.array([np.median(P_PP[dm][s]) for s in SIZES])
        for s in SIZES:
            ax.scatter([CELLS[s]] * 3, P_PP[dm][s], s=16, color=c, alpha=0.45, lw=0, zorder=3)
        ax.plot(xs, med, "-o", color=c, ms=7, mec=th["surface"], mew=1.5, zorder=4)
        A, B = powerfit(xs, med)
        xe = np.linspace(348, 900 if dm == 0.1 else MAX_CELLS, 60)
        ax.plot(xe, A * xe ** B, "--", color=c, lw=1.5, zorder=2)
        yl = A * xe[-1] ** B + {0.9: 0.010, 0.2: 0.026, 0.1: 0.0}[dm]
        ax.text(xe[-1] + 10, yl, f"{lab} (≈N^{B:.2f})", color=th["text"], fontsize=9, va="center")
    # dm 0.1 extrapolation crossing
    A, B = powerfit(xs, np.array([np.median(P_PP[0.1][s]) for s in SIZES]))
    n10 = (0.10 / A) ** (1 / B)
    ax.annotate(f"dm 0.1 fit reaches 10%\nonly near {n10:.0f} cells\n(extrapolated, never grown)",
                xy=(n10, 0.10), xytext=(830, 0.03), fontsize=9, color=th["text"],
                arrowprops=dict(arrowstyle="->", color=th["text2"], lw=1))
    ax.set_xlim(90, 1060)
    ax.set_ylim(0, 0.40)
    ax.set_xlabel("Cells in the tissue (pyramidal + interneuron, constant density)")
    ax.set_ylabel("Pyr → Pyr connection probability")
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    ax.set_title("Bigger tissue lowers connection probability, but too slowly")
    ax.text(0, -0.17, "Dots: 3 seeds; line: median; dashed: power-law fit extrapolated. Source: morph_tests2 (39 growths).",
            transform=ax.transAxes, fontsize=8.5, color=th["text2"])
    save(fig, "fig_a_connprob_vs_size", mode)


# ---------------------------------------------------------------- (b)
def fig_b(th, mode):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.6))
    dms = [0.1, 0.2, 0.9]
    for i, s in enumerate(SIZES):
        c = th["ramp"][i]
        a1.plot(dms, [BALL[d][s] for d in dms], "-o", color=c, ms=6, mec=th["surface"], mew=1.2)
        a2.plot(dms, [REACH[d][s] for d in dms], "-o", color=c, ms=6, mec=th["surface"], mew=1.2)
        a1.plot([], [], "-o", color=c, label=f"{s} ({CELLS[s]} cells)")
        if s in ("x1", "x3"):
            a2.text(0.93, REACH[0.9][s], f"{s}", fontsize=8.5, va="center", color=th["text"])
    a1.scatter([0.5], [A05["ball"]], s=40, facecolor="none", edgecolor=th["ramp"][0], lw=1.5, zorder=5)
    a1.text(0.53, A05["ball"] * 0.35, "dm 0.5, x1\n(earlier test)", fontsize=8, ha="left", color=th["text2"])
    a2.scatter([0.5], [A05["reach"]], s=40, facecolor="none", edgecolor=th["ramp"][0], lw=1.5, zorder=5)
    a1.axhspan(0.5, 2, color=th["band"], lw=0, zorder=0)
    a1.text(0.105, 1.05, "uniform neuropil ≈ 1 (our expectation, 0.5–2)", fontsize=8.5, color=th["text2"])
    a1.set_yscale("log"); a1.set_xscale("log"); a2.set_xscale("log")
    for a in (a1, a2):
        a.set_xticks(dms + [0.5]); a.set_xticklabels(["0.1", "0.2", "0.9", "0.5"])
        a.minorticks_off(); a.set_xlim(0.085, 1.6)
        a.set_xlabel("Axon attraction weight dm (log scale)")
    a1.set_ylim(0.5, 10000)
    a1.legend(loc="upper left", fontsize=8.5, title="tissue size", title_fontsize=8.5)
    a1.set_ylabel("Axon ball index (centre / rim density, log)")
    a1.set_title("Lower dm removes the axon ball")
    a2.axhspan(390, 870, color=th["band"], lw=0, zorder=0)
    a2.text(0.105, 840, "CA1 basket-cell axon reach 390–870 µm", fontsize=8.5, color=th["text2"], va="top")
    a2.set_ylim(0, 900)
    a2.set_ylabel("Interneuron axon max reach (µm)")
    a2.set_title("…and lets interneuron axons reach further")
    fig.text(0.0, -0.04, "Median of 3 seeds per point (morph_tests2). Reach passes 390 µm only at x3, dm 0.1 (399 µm).",
             fontsize=8.5, color=th["text2"])
    fig.tight_layout()
    save(fig, "fig_b_ball_reach_vs_dm", mode)


# ---------------------------------------------------------------- (c)
def fig_c(th, mode):
    fig, ax = plt.subplots(figsize=(7.6, 4.5))
    xs = np.array([CELLS[s] for s in SIZES])
    ax.axhline(4, color=th["text2"], ls="--", lw=1.2)
    ax.text(262, 4.08, "bar: ≥ 4 synapses per connected Int→Pyr pair", fontsize=9, color=th["text2"], va="bottom")
    for dm in (0.9, 0.2, 0.1):
        key, lab = DM_STYLE[dm]
        c = th[key]
        for s in SIZES:
            ax.scatter([CELLS[s]] * 3, SPP_IP[dm][s], s=16, color=c, alpha=0.45, lw=0)
        med = [np.median(SPP_IP[dm][s]) for s in SIZES]
        ax.plot(xs, med, "-o", color=c, ms=7, mec=th["surface"], mew=1.5)
        ax.text(xs[-1] + 10, med[-1], lab, fontsize=9, va="center", color=th["text"])
    ax.set_xlim(95, 450); ax.set_ylim(0, 5.5)
    ax.set_xlabel("Cells in the tissue")
    ax.set_ylabel("Int → Pyr synapses per connected pair")
    ax.set_title("Spreading the axons costs synapses per pair")
    ax.text(0, -0.2, "Dots: 3 seeds; line: median (morph_tests2). Only dm 0.9 at x1 meets the bar (2 of 3 seeds).",
            transform=ax.transAxes, fontsize=8.5, color=th["text2"])
    save(fig, "fig_c_int_pyr_syn_per_pair", mode)


# ---------------------------------------------------------------- (d)
# (label, family, s66666 tuple, s77777 tuple); tuple = (25% recruit, 50% compl, 75% compl, full, median last ms, max last ms)
DESIGNS = [
    ("Strong learned weights (r 1.0, 3 s)", "neuron_reset_ahp", (0, 5, 6, 1, 413, 515), (0, 6, 6, 1, 383, 442)),
    ("+ slow AHP x3, 9 s spacing", "neuron_reset_ahp B1", (0, 6, 6, 1, 196, 261), (0, 5, 6, 1, 119, 149)),
    ("+ slow AHP x2, NMDA r 0.56, 9 s", "neuron_reset_ahp B1", (0, 5, 6, 1, 164, 166), (0, 2, 6, 1, 25, 90)),
    ("rho 16.5, uniform", "neuron_reset_ahp B2", (0, 0, 4, 1, 7.9, 17.6), (0, 0, 4, 1, 7.7, 9.0)),
    ("rho 16.0 + 2-spike cue", "neuron_reset_ahp C", (4, 6, 6, 1, 298, 314), (2, 4, 6, 1, 285, 303)),
    ("rho 16.5 + boost weak members (new cues)", "neuron_reset_ahp E", (0, 0, 5, 1, 7.0, 8.4), (0, 0, 5, 1, 5.9, 9.1)),
    ("BASE: stored recipe (new cues)", "math_tests P2", (0, 0, 6, 1, 7.3, 8.7), (0, 0, 4, 1, 8.6, 9.1)),
    ("CASC: cascade-minimal rho", "math_tests P2", (0, 0, 5, 1, 7.8, 11.6), (0, 0, 5, 1, 7.2, 8.2)),
    ("RN: reduced-model search", "math_tests P2", (0, 0, 5, 1, 7.0, 8.2), (0, 0, 3, 1, 9.6, 11.9)),
    ("W13: slack-ranked boost", "math_tests P2", (0, 0, 4, 1, 8.1, 10.2), (0, 0, 4, 1, 8.5, 9.9)),
    ("LPS: max-slack LP", "math_tests P2", (0, 0, 4, 1, 7.9, 10.7), (0, 0, 3, 1, 8.5, 9.9)),
    ("E20: rho ≈ 20.5 (50% target)", "math_tests P2", (1, 6, 6, 1, 327, 371), (2, 5, 6, 1, 388, 416)),
]


def fig_d(th, mode):
    from matplotlib.colors import ListedColormap, BoundaryNorm
    rows = []
    for lab, fam, a, b in DESIGNS:
        rows.append((lab, "s66666", a, fam))
        rows.append(("", "s77777", b, fam))
    n = len(rows)
    fig = plt.figure(figsize=(11, 10.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 1.15], wspace=0.05)
    ah = fig.add_subplot(gs[0]); at = fig.add_subplot(gs[1], sharey=ah)
    cmap = ListedColormap(th["heat"]); norm = BoundaryNorm([-0.5, 0.5, 1.5, 2.5, 3.5, 4.5, 6.5], cmap.N)
    M = np.zeros((n, 4))
    for i, (_, _, t, _) in enumerate(rows):
        M[i] = [t[0], t[1], t[2], t[3] * 6]
    ah.imshow(M, cmap=cmap, norm=norm, aspect="auto", extent=(-0.5, 3.5, n - 0.5, -0.5))
    for i, (_, _, t, _) in enumerate(rows):
        vals = [f"{t[0]}/6", f"{t[1]}/6", f"{t[2]}/6", f"{t[3]}/1"]
        for j, v in enumerate(vals):
            k = M[i, j]
            dark_cell = (k >= 4) if mode == "light" else (k >= 2 and k < 5)
            col = "#ffffff" if (mode == "light" and k >= 4) else ("#191919" if (mode == "dark" and k >= 5) else th["text"])
            ah.text(j, i, v, ha="center", va="center", fontsize=9, color=col)
    ah.set_xticks(range(4))
    ah.set_xticklabels(["25% cue\n(recruited;\nshould be 0)", "50% cue\ncompleted", "75% cue\ncompleted", "full cue\ncompleted"], fontsize=9)
    ah.xaxis.tick_top(); ah.grid(False)
    ah.set_yticks(range(n))
    ah.set_yticklabels([f"{r[0]}  {r[1]}" if r[0] else r[1] for r in rows], fontsize=9)
    for i in range(2, n, 2):
        ah.axhline(i - 0.5, color=th["surface"], lw=3)
        at.axhline(i - 0.5, color=th["grid"], lw=1)
    for s in ah.spines.values():
        s.set_visible(False)
    # termination panel
    at.axvspan(0.8, 100, color=th["band"], lw=0, zorder=0)
    at.text(1.0, -0.9, "target: ends within 100 ms", fontsize=9, color=th["text2"], va="bottom")
    for i, (_, _, t, _) in enumerate(rows):
        med, mx = t[4], t[5]
        c = th["s1"] if mx <= 100 else th["s2"]
        at.plot([med, mx], [i, i], color=c, lw=2, solid_capstyle="round")
        at.scatter([med], [i], s=40, color=c, zorder=3, edgecolor=th["surface"], lw=1)
        at.text(mx * 1.12, i, f"{med:g} ms" if med >= 10 else f"{med:.1f} ms", va="center", fontsize=8.5, color=th["text"])
    at.set_xscale("log"); at.set_xlim(0.8, 2000)
    at.set_xlabel("Last spike after the cue: median (dot) to max (line end), ms, log scale")
    at.tick_params(labelleft=False); at.grid(axis="y", visible=False)
    at.set_ylim(n - 0.5, -1.2)
    h1 = plt.Line2D([], [], color=th["s1"], marker="o", lw=2, label="all events end ≤ 100 ms")
    h2 = plt.Line2D([], [], color=th["s2"], marker="o", lw=2, label="some events run > 100 ms (ignition)")
    at.legend(handles=[h1, h2], loc="lower left", bbox_to_anchor=(0.0, 1.02), fontsize=9)
    fig.suptitle("Completion vs cue size, and how fast events end, for every weight and neuron design tested",
                 x=0.12, ha="left", fontsize=12.5, fontweight="bold", y=0.995)
    fig.text(0.12, 0.035,
             "Each row: one simulation, 6 cues per size (one cue draw), single-spike cue unless stated. Rows 1–6: neuron_reset_ahp; "
             "rows 7–12: math_tests phase 2 (new cues).\nNo row completes most 50% cues AND ends within 100 ms. Every row with ≥ 4/6 at 50% ignites (119–416 ms); the best fast row reaches 2/6.",
             fontsize=8.5, color=th["text2"])
    save(fig, "fig_d_completion_vs_cue", mode)


# ---------------------------------------------------------------- (e)
def fig_e(th, mode):
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.axvspan(16.5, 17.4, color=th["s2"], alpha=0.22, lw=0)
    ax.axvspan(17.4, 23.5, color=th["s2"], alpha=0.10, lw=0)
    ax.text(16.55, 3.45, "ignition starts\n16.5–17.4 nS\n(model dependent)", fontsize=9, color=th["text"], va="top")
    ax.text(19.2, 3.45, "events ignite and run 200–400 ms", fontsize=9, color=th["text"], va="top")
    bars = [
        (2.4, 16.3, 16.6, th["s1"], "75% cues need rho 16.3–16.6 nS", "right at the ignition edge: a narrow (~10%) window"),
        (1.4, 20.4, 21.3, th["s1"], "50% cues need rho 20.4–21.3 nS", "20–25% above ignition: no window"),
    ]
    for y, lo, hi, c, lab, note in bars:
        ax.plot([lo, hi], [y, y], color=c, lw=9, solid_capstyle="butt")
        ax.text(lo - 0.15, y + 0.28, lab, fontsize=10, ha="left", color=th["text"], fontweight="bold")
        ax.text(lo - 0.15, y - 0.38, note, fontsize=9, ha="left", color=th["text2"])
    # simulated passes / ignitions
    sims_ok = [16.5, 16.39, 16.5, 16.15, 16.9, 17.1]
    sims_ig = [20.45, 20.62]
    ax.scatter(sims_ok, [0.5] * len(sims_ok), marker="o", s=45, color=th["s1"], edgecolor=th["surface"], zorder=4)
    ax.scatter(sims_ig, [0.5] * 2, marker="X", s=60, color=th["s2"], edgecolor=th["surface"], zorder=4)
    ax.text(14.05, 0.5, "simulated designs", fontsize=9, va="center", color=th["text2"])
    ax.text(16.1, 0.12, "75% passes, end ≤ 12 ms", fontsize=8.5, color=th["text2"])
    ax.text(20.1, 0.12, "E20: 50% completes, ignites", fontsize=8.5, color=th["text2"])
    ax.set_xlim(14, 23.5); ax.set_ylim(-0.1, 3.6)
    ax.set_yticks([]); ax.grid(axis="y", visible=False); ax.spines["left"].set_visible(False)
    ax.set_xlabel("Dominant eigenvalue rho of the 17-member AMPA matrix (nS)")
    ax.set_title("Why weights alone cannot give 50% completion that ends fast")
    ax.text(0, -0.27, "Needed-rho ranges: cascade-minimal random search in the threshold model (math_tests C3), not a proof. "
            "Ignition range and simulated points: NES runs.", transform=ax.transAxes, fontsize=8.5, color=th["text2"])
    save(fig, "fig_e_rho_window", mode)


# ---------------------------------------------------------------- (f)
def fig_f(th, mode):
    fig = plt.figure(figsize=(13, 7.6))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 130); ax.set_ylim(0, 76); ax.axis("off")

    def box(x, y, w, h, title, body, edge=None):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.0",
                           fc=th["box"], ec=edge or th["boxedge"], lw=1.4)
        ax.add_patch(p)
        ax.text(x + 1.2, y + h - 1.3, title, fontsize=10.5, fontweight="bold", va="top", color=th["text"])
        ax.text(x + 1.2, y + h - 5.2, body, fontsize=9.3, va="top", color=th["text"], linespacing=1.4)

    def arrow(x1, y1, x2, y2):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=15,
                                     color=th["text2"], lw=1.5))

    ax.text(1.5, 74.5, "What the Lean proofs say (toy threshold model, machine-checked, not NES)",
            fontsize=13, fontweight="bold", va="top", color=th["text"])
    box(1.5, 48, 33, 20, "Excitation only, one threshold",
        "k cells, weights ≥ 0. A cell fires when its\nsummed input ≥ T. Same T to recruit\n"
        "and to sustain. Any weights, any input\ncap, any k.")
    arrow(35.5, 58, 40.5, 58)
    box(41, 48, 37, 20, "Proved: no window",
        "If every cell can be recruited by some cue,\nthe all-on state never stops after the cue\n"
        "is removed (Theorem A).\nTrue for 50% and 75% cues alike.", edge=th["s2"])
    ax.text(82, 67, "So one more ingredient must make the all-on\nstate unstable, while still allowing\n"
            "recruitment from m of k cells and silence\nfor s of k cells.", fontsize=9.6, va="top", color=th["text"],
            linespacing=1.4)
    ax.text(82, 53.5, "Shared condition for all four below:", fontsize=9.8, va="top", color=th["text"], fontweight="bold")
    ax.text(82, 49.8, "s·w < T ≤ m·w   (here 4·w < T ≤ 9·w,\nk = 17, m = 9, s = 4, w = pair weight)", fontsize=9.6,
            va="top", color=th["text"], linespacing=1.4)
    arrow(59.5, 47.2, 59.5, 40.5)
    ax.text(61, 44, "add ONE slow, non-cooperative variable → a window exists for every 9-of-17 and 4-of-17 cue",
            fontsize=9.6, color=th["text2"], va="center")
    W, gap = 30.2, 2.0
    mech = [
        ("(a) Separate sustain threshold", "Ts > Tc. Window iff\ns·w < Tc ≤ m·w  and  Ts > (k−1)·w,\n"
         "i.e. Ts / Tc > 16/9 ≈ 1.78.\n\nProved symbolically\n(any k, m, s, w)."),
        ("(b) Short-term depression", "Ends if (k−1)·w·x_floor < T\n(x = remaining resources).\n"
         "Event ≈ (X − T/((k−1)w))/d + 1 steps.\n\nProved: one instance + sweeps;\nd = 0 ignites forever."),
        ("(c) Adaptation", "Event length exactly\nD = ⌊((k−1)w − T)/α⌋ + 1 steps.\n"
         "For D ≤ D_max: α > ((k−1)w − T)/D_max.\n\nProved for α = 1..100;\nα = 0 ignites forever."),
        ("(d) Delayed inhibition", "Delay L ≥ recruitment time and\nγ·(cue output) > (k−1)w − T.\n"
         "Event length = L steps.\n\nProved for γ = 1..4, L = 1..6;\nγ = 0 ignites forever."),
    ]
    for i, (t, b) in enumerate(mech):
        box(1.5 + i * (W + gap), 12, W, 26, t, b, edge=th["s1"])
    ax.text(1.5, 7.5, "Toy model: uniform weights (existence part), discrete synchronous steps, cue held 2 steps, "
            "no noise or background input, no conductances or NMDA.\nInter-cue recovery conditions are derived by hand, "
            "not checked. Use these as hypotheses for NES tests, not as predictions of NES numbers.\n"
            "Source: math_tests/lean_proof (Lean 4.36, no sorry, no native_decide).",
            fontsize=8.8, color=th["text2"], va="top", linespacing=1.4)
    save(fig, "fig_f_lean_result", mode)


# ---------------------------------------------------------------- (g)
def fig_g(th, mode):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.4))
    allx, ally = [], []
    for s in SIZES:
        h = np.array(GROW_S[s]) / 3600
        a1.scatter([CELLS[s]] * len(h), h, s=16, color=th["s1"], alpha=0.5, lw=0)
        allx += [CELLS[s]] * len(h); ally += list(h)
    xx = np.linspace(100, MAX_CELLS, 100)
    fit = 0.106 * xx ** 2.14 / 3600
    a1.plot(xx[xx <= 348], fit[xx <= 348], color=th["s1"])
    a1.plot(xx[xx >= 348], fit[xx >= 348], "--", color=th["s1"], lw=1.5)
    a1.text(MAX_CELLS, fit[-1], f"  ≈{fit[-1]:.0f} h at {MAX_CELLS}\n  cells (extrapolated)", fontsize=8.5,
            va="center", color=th["text"])
    a1.text(130, 15, "fit: time ∝ N^2.14", fontsize=9, color=th["text"])
    a1.set_xlim(90, 700); a1.set_ylim(0, 24)
    a1.set_xlabel("Cells"); a1.set_ylabel("Growth time per model (h)")
    a1.set_title("Growth time grows ~N²")
    for s, v in RSS_AFTER.items():
        a2.scatter([CELLS[s]] * 3, v, s=30, color=th["s1"], label="after batch" if s == "x1.5" else None, zorder=3)
    for s, v in RSS_PEAK.items():
        a2.scatter([CELLS[s]] * 3, v, s=30, facecolor="none", edgecolor=th["s2"], lw=1.5,
                   label="peak during batch" if s == "x2" else None, zorder=3)
    a2.axhline(10, color=th["text2"], ls=":", lw=1.2)
    a2.text(100, 10.2, "restart threshold we set (10 GB); never reached", fontsize=8.5, color=th["text2"], va="bottom")
    a2.set_xlim(90, 400); a2.set_ylim(0, 12)
    a2.set_xlabel("Cells per model"); a2.set_ylabel("NES memory (RSS), GB per instance")
    a2.set_title("Memory stays small")
    a2.legend(loc="lower right", fontsize=9)
    fig.text(0.0, -0.05, "Contended timings: 3 growths per NES instance, up to 27 at once on the machine. Memory is per instance "
             "running 3 growths. 39/39 growths finished, 0 failures (morph_tests2).", fontsize=8.5, color=th["text2"])
    fig.tight_layout()
    save(fig, "fig_g_cost_scaling", mode)


if __name__ == "__main__":
    for mode, th in THEMES.items():
        setup(th)
        for f in (fig_a, fig_b, fig_c, fig_d, fig_e, fig_f, fig_g):
            f(th, mode)
    print("done")
