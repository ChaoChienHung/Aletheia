"""Verifier charts for the final presentation (FEVER dev 900, title retrieval).

verifier-results-dev900.png: Base vs SFT (5,500) vs SFT->GRPO (4,500+1,000): Acc, FEVER, Ev F1,
    and ECE.
verifier-output-order.png: verdict-first vs evidence-first, same 4,500 SFT and
    1,000 GRPO claims; strict FEVER and NEI recall.

Run: python reports/figures/verifier_results_chart.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import to_rgb
from matplotlib.patches import Patch

HERE = Path(__file__).parent
INK, MUTED = "#17313a", "#5f7075"
BG = "#eef5f3"  # slide background; colours are pre-blended so no transparency is needed
TEAL, CORAL, GREY = "#2f7f74", "#e9826b", "#8c9a9b"

# Equal-data comparison on the original 5,895-claim pool, plus the base model.
# ECE keeps the teacher-screened 5,500-pool values (base / SFT 5,500 / GRPO 4,500+1,000):
# the 4,695 + 1,200 GRPO run reads its verdict probability from a format template copied
# inside <think>, so its own ECE (0.526) is not usable.
# name, colour, accuracy, FEVER, evidence F1
RESULTS = [
    ("Base model", GREY, 47.6, 34.6, 0.429),
    ("SFT\n(5,895)", TEAL, 74.6, 66.3, 0.628),
    ("SFT → GRPO\n(4,695 + 1,200)", CORAL, 76.2, 67.2, 0.737),
]
ECE = [0.311, 0.046, 0.247]  # token-probability ECE, direct or final-answer aligned
SHORT = ["Base", "SFT", "SFT → GRPO"]
METRICS = [("Accuracy", 1.0, None), ("Strict FEVER", 0.62, None), ("Evidence F1 ×100", 0.35, "///")]

# stage -> (verdict-first, evidence-first); base = untrained Qwen3.5-2B direct prompt,
# SFT = 4,500 disjoint SFT, SFT -> GRPO = + 1,000 CoT-GRPO (same claim IDs in both orders)
ORDER = {
    "NEI recall": {"Base": (14.0, 2.3), "SFT": (71.3, 75.7), "SFT → GRPO": (67.7, 33.7)},
    "Strict FEVER": {"Base": (34.6, 32.1), "SFT": (67.6, 68.1), "SFT → GRPO": (67.3, 58.0)},
}


def tint(color, alpha):
    c, b = to_rgb(color), to_rgb(BG)
    return tuple(alpha * x + (1 - alpha) * y for x, y in zip(c, b))


def style(ax):
    ax.set_facecolor("none")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#b9c6c3")
    ax.tick_params(colors=MUTED, length=0)
    ax.grid(axis="y", color="#d6e0de", linewidth=0.8)
    ax.set_axisbelow(True)


def label(ax, x, v):
    ax.text(x, v + 1.2, f"{v:.1f}", ha="center", va="bottom", fontsize=12, color=INK,
            fontweight="bold")


def results_chart():
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(16, 6.2), dpi=200,
                                  gridspec_kw={"width_ratios": [2.6, 1], "wspace": 0.12})
    fig.patch.set_facecolor(BG)
    width = 0.27
    for i, (_, color, *vals) in enumerate(RESULTS):
        vals = [vals[0], vals[1], vals[2] * 100]
        for j, (_, alpha, hatch) in enumerate(METRICS):
            x = i + (j - 1) * width
            ax.bar(x, vals[j], width * 0.94, color=tint(color, alpha), hatch=hatch, linewidth=0)
            label(ax, x, vals[j])
    ax.set_xticks(range(len(RESULTS)), [r[0] for r in RESULTS], fontsize=14, color=INK)
    ax.set_ylim(0, 86)
    ax.set_yticks([0, 20, 40, 60, 80])
    ax.legend(handles=[Patch(facecolor=tint(MUTED, a), hatch=h, edgecolor="white", label=n)
                       for n, a, h in METRICS],
              loc="lower right", frameon=False, fontsize=13, ncol=3, bbox_to_anchor=(1.0, 1.0))
    style(ax)

    for i, (_, color, *_rest) in enumerate(RESULTS):
        v = ECE[i]
        if v is None:
            ax2.text(i, 0.012, "n/a", ha="center", va="bottom", fontsize=12, color=MUTED)
            continue
        ax2.bar(i, v, 0.62, color=color, linewidth=0)
        ax2.text(i, v + 0.012, f"{v:.3f}", ha="center", va="bottom", fontsize=12, color=INK,
                 fontweight="bold")
    ax2.set_xticks(range(len(RESULTS)), SHORT, fontsize=13, color=INK)
    ax2.set_ylim(0, 0.4)
    ax2.set_title("ECE (lower is better)", loc="left", fontsize=14, color=MUTED, pad=12)
    style(ax2)
    out = HERE / "verifier-results-dev900.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.15, facecolor=BG)
    print(out)


def order_chart():
    fig, axes = plt.subplots(1, 2, figsize=(14, 6.2), dpi=200, gridspec_kw={"wspace": 0.16})
    fig.patch.set_facecolor(BG)
    width = 0.38
    for ax, (metric, stages) in zip(axes, ORDER.items()):
        for i, (vf, ef) in enumerate(stages.values()):
            for k, (v, color) in enumerate(((vf, TEAL), (ef, CORAL))):
                x = i + (k - 0.5) * width
                ax.bar(x, v, width * 0.94, color=color, linewidth=0)
                label(ax, x, v)
        ax.set_xticks(range(len(stages)), list(stages), fontsize=14, color=INK)
        ax.set_ylim(0, 86)
        ax.set_yticks([0, 20, 40, 60, 80])
        ax.set_title(metric, loc="left", fontsize=16, color=INK, pad=12)
        style(ax)
    fig.legend(handles=[Patch(facecolor=TEAL, label="Verdict-first"),
                        Patch(facecolor=CORAL, label="Evidence-first")],
               loc="upper right", frameon=False, fontsize=13, ncol=2, bbox_to_anchor=(0.98, 1.04))
    out = HERE / "verifier-output-order.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.15, facecolor=BG)
    print(out)


def main():
    plt.rcParams.update({"font.family": ["Helvetica", "DejaVu Sans"], "font.size": 13,
                         "hatch.color": "white", "hatch.linewidth": 1.2})
    results_chart()
    order_chart()


if __name__ == "__main__":
    main()
