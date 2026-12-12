"""Figures for the T11 paper (HW11/paper/fig/*.pdf), drawn from the cached results only.

Usage: python -I scripts/paper_figures.py
"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Ellipse, FancyBboxPatch  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from certify_t10 import conformal_upper  # noqa: E402
from common import OUT, ROOT  # noqa: E402

FIG = os.path.join(ROOT, "..", "HW11", "paper", "fig")
ACC, GREY, INK = "#B4441B", "#8C8C8C", "#1F1F1F"
plt.rcParams.update({"font.family": "serif", "font.size": 8, "axes.linewidth": 0.6, "pdf.fonttype": 42})


def strip(ax, vals, x0, w, U, mark=None, tau=None, s=9):
    v = np.sort(vals)
    xs = x0 + (np.arange(len(v)) + 0.5) * w / len(v)
    col = [ACC if (mark is not None and mark(x)) else GREY for x in v]
    ax.scatter(xs, 100 * v, s=s, c=col, linewidths=0.3, edgecolors="white", zorder=3)
    ax.plot([x0, x0 + w], [100 * U] * 2, ls="--", lw=0.8, c=INK, zorder=2)
    if tau is not None:
        ax.plot([x0, x0 + w], [100 * tau] * 2, lw=0.8, c=ACC, zorder=2)


def fig_pipeline():
    fig, ax = plt.subplots(figsize=(6.3, 1.6))
    ax.set_xlim(0, 100); ax.set_ylim(-2, 24); ax.axis("off")
    boxes = [(1, "1. Bank of\ncompleted reviews", "same agents\n(prompt hash),\nsame label, K $\\geq$ 30"),
             (21, "2. Per bank\nreview k", "$e_{1k}$, $e_{2k}$,\nescape $r_k$,\nrescues"),
             (41, "3. Three-part\ncertificate", "$U$ (pair),\n$U_1, U_2$ at $\\alpha/2$,\nratio $R$ + bound"),
             (61, "4. Decision before\nscreening", "pair / one agent /\nnone; CRC and\n$P(r>\\tau)$ bounds"),
             (81, "5. During and\nafter screening", "anchor flag;\nadd to bank;\nadaptive $\\alpha$")]
    for x, h, b in boxes:
        ax.add_patch(FancyBboxPatch((x, 2), 17.5, 20, boxstyle="round,pad=0.3,rounding_size=1.2", fc="#F3F3F1", ec="#DADAD6", lw=0.6))
        ax.text(x + 8.75, 17.6, h, ha="center", va="center", fontsize=6.6, weight="bold", color=INK)
        ax.text(x + 8.75, 8.0, b, ha="center", va="center", fontsize=6.0, color="#3A3A3A")
    for x in (19.2, 39.2, 59.2, 79.2):
        ax.annotate("", xy=(x + 1.6, 12), xytext=(x, 12), arrowprops=dict(arrowstyle="->", lw=0.8, color=GREY))
    ax.annotate("", xy=(10, 1.2), xytext=(90, 1.2), arrowprops=dict(arrowstyle="->", lw=0.6, color=GREY, connectionstyle="arc3,rad=0.1"))
    ax.text(50, -2.6, "completed reviews join the bank", ha="center", fontsize=6, color=GREY)
    fig.savefig(os.path.join(FIG, "pipeline.pdf"), bbox_inches="tight")


def fig_venn_strip():
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    r = np.array([x["pairs"]["C2"]["r"] for x in rows.values()])
    U = conformal_upper(list(r))
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.3, 1.9), gridspec_kw={"width_ratios": [1, 1.25]})
    a.set_xlim(0, 10); a.set_ylim(0, 6); a.axis("off")
    a.add_patch(Ellipse((3.6, 3.0), 4.4, 3.6, fc=GREY, alpha=0.25, ec="#5C5C5C", lw=0.8))
    a.add_patch(Ellipse((6.3, 3.0), 4.8, 3.6, fc=ACC, alpha=0.22, ec=ACC, lw=0.8))
    a.text(2.4, 3.0, "1.9%\n(36)", ha="center", va="center", fontsize=8)
    a.text(4.95, 3.0, "5.5%\n(105)", ha="center", va="center", fontsize=9, weight="bold", color=ACC)
    a.text(7.6, 3.0, "3.6%\n(68)", ha="center", va="center", fontsize=8)
    a.text(2.6, 5.25, "$e_1$ DeepSeek 7.4%", fontsize=7.5, ha="center")
    a.text(7.4, 5.25, "$e_2$ Kimi 9.1%", fontsize=7.5, ha="center", color=ACC)
    a.text(5.0, 0.45, "both miss = escape; independence predicts 0.68% (lift 8.2)", fontsize=6.5, ha="center")
    a.set_title("(a) 1,896 included studies, 80 reviews", fontsize=7.5, loc="left")
    strip(b, r, 0, 1, U, mark=lambda x: x > U, tau=0.05, s=8)
    b.set_xlim(-0.02, 1.18); b.set_xticks([]); b.set_ylabel("escape $r$ (%)")
    for sp in ("top", "right"): b.spines[sp].set_visible(False)
    b.text(1.01, 100 * U, f"$U$ = {100*U:.1f}%", va="center", fontsize=7)
    b.text(1.01, 5, "$\\tau$ = 5%", va="center", fontsize=7, color=ACC)
    b.set_title("(b) escape per review, sorted (50 of 80 at 0)", fontsize=7.5, loc="left")
    fig.tight_layout(w_pad=0.5)
    fig.savefig(os.path.join(FIG, "venn_strip.pdf"), bbox_inches="tight")


def fig_banks():
    rows = json.load(open(os.path.join(OUT, "scores_t10.json")))
    sp = json.load(open(os.path.join(ROOT, "data", "splits_t10.json")))
    rof = lambda t: rows[t]["pairs"]["C2"]["r"]
    fig, axes = plt.subplots(1, 2, figsize=(6.3, 1.75), sharey=True)
    for ax, (name, title) in zip(axes, (("type", "(a) other type, large bank: DTA (45) $\\to$ Intervention (35)"),
                                        ("time_intervention", "(b) same type, small bank: earlier (10) $\\to$ later Intervention (25)"))):
        bank = np.array([rof(t) for t in sp[name]["calibration"]]); test = np.array([rof(t) for t in sp[name]["test"]])
        U = conformal_upper(list(bank))
        strip(ax, bank, 0, 0.42, U, s=8)
        strip(ax, test, 0.55, 0.45, U, mark=lambda x: x > U, s=8)
        held = int(np.sum(test <= U))
        ax.set_xticks([0.21, 0.775]); ax.set_xticklabels(["bank", "new reviews"])
        ax.set_title(title, fontsize=7, loc="left")
        ax.text(0.02, 0.95, f"$U$ = {100*U:.1f}%, coverage {held}/{len(test)} = {100*held/len(test):.0f}%",
                transform=ax.transAxes, ha="left", va="top", fontsize=7, color=ACC if held / len(test) < 0.9 else INK)
        for s in ("top", "right"): ax.spines[s].set_visible(False)
    axes[0].set_ylabel("escape $r$ (%)")
    fig.tight_layout(w_pad=0.8)
    fig.savefig(os.path.join(FIG, "banks.pdf"), bbox_inches="tight")


if __name__ == "__main__":
    os.makedirs(FIG, exist_ok=True)
    fig_pipeline(); fig_venn_strip(); fig_banks()
    print("figures written to", os.path.abspath(FIG))
