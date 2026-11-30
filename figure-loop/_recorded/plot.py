"""Cohort tumour mutational burden figure: distribution, ranking, cumulative."""

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

DATA = Path("data/cohort.tsv")
OUT = Path("figure.png")

MM = 1 / 25.4
FIG_W_MM, FIG_H_MM = 180, 95
DPI = 300
FONT_SIZE = 7
FONT_FAMILY = "DejaVu Sans"

# Okabe-Ito, one colour per tumour type, shared across panels A and B.
PALETTE = ["#0072B2", "#E69F00", "#009E73", "#CC79A7", "#56B4E9"]
COHORT_COLOUR = "#333333"


def load(path):
    rows = list(csv.DictReader(path.open(), delimiter="\t"))
    by_type = {}
    for row in rows:
        by_type.setdefault(row["tumour_type"], []).append(float(row["tmb_per_mb"]))
    return {k: np.array(v) for k, v in by_type.items()}, np.array(
        [float(r["tmb_per_mb"]) for r in rows]
    )


def theme(font_size=FONT_SIZE, family=FONT_FAMILY):
    plt.rcParams.update(
        {
            "font.family": family,
            "font.size": font_size,
            "axes.titlesize": font_size,
            "axes.labelsize": font_size,
            "xtick.labelsize": font_size,
            "ytick.labelsize": font_size,
            "legend.fontsize": font_size,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.linewidth": 0.6,
            "xtick.major.width": 0.6,
            "ytick.major.width": 0.6,
            "lines.linewidth": 1.0,
        }
    )


def panel_a(ax, by_type, order, colours, xlim):
    rng = np.random.default_rng(0)
    for i, name in enumerate(order):
        values = by_type[name]
        ax.boxplot(
            values,
            positions=[i],
            orientation="horizontal",
            widths=0.55,
            showfliers=False,
            medianprops={"color": "black", "linewidth": 1.0},
            boxprops={"color": "black", "linewidth": 0.6},
            whiskerprops={"color": "black", "linewidth": 0.6},
            capprops={"color": "black", "linewidth": 0.6},
        )
        ax.scatter(
            values,
            i + rng.uniform(-0.16, 0.16, size=values.size),
            s=9,
            color=colours[name],
            edgecolor="white",
            linewidth=0.3,
            zorder=3,
            label=name,
        )
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order)
    ax.set_ylim(-0.6, len(order) - 0.4)
    ax.set_xlim(*xlim)
    ax.set_xlabel("Burden (mutations/Mb)")
    ax.set_ylabel("Tumour type")
    ax.set_title("A. Burden by tumour type", loc="left")


def panel_b(ax, medians, order, colours, xlim):
    ax.barh(
        range(len(order)),
        [medians[n] for n in order],
        height=0.6,
        color=[colours[n] for n in order],
        edgecolor="none",
    )
    for i, name in enumerate(order):
        ax.text(
            medians[name] + 0.02 * xlim[1],
            i,
            f"{medians[name]:.1f}",
            va="center",
            ha="left",
        )
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order)
    ax.set_ylim(-0.6, len(order) - 0.4)
    ax.set_xlim(*xlim)
    ax.set_xlabel("Median burden (mutations/Mb)")
    ax.set_ylabel("Tumour type")
    ax.set_title("B. Ranked by median", loc="left")


def panel_c(ax, values, xlim):
    x = np.sort(values)
    y = np.arange(1, x.size + 1) / x.size
    ax.step(
        np.concatenate([[xlim[0]], x]),
        np.concatenate([[0.0], y]),
        where="post",
        color=COHORT_COLOUR,
    )
    ax.set_xlim(*xlim)
    ax.set_ylim(0, 1.02)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_xlabel("Burden (mutations/Mb)")
    ax.set_ylabel("Cumulative fraction of cohort")
    ax.set_title("C. Cohort cumulative", loc="left")


def build(by_type, values, out, fig_w_mm, fig_h_mm, dpi, xlim=None):
    theme()
    medians = {k: float(np.median(v)) for k, v in by_type.items()}
    order = sorted(medians, key=medians.get)  # lowest at the bottom
    colours = dict(zip(sorted(by_type), PALETTE))
    xlim = xlim or (0, float(values.max()) * 1.08)

    fig, axes = plt.subplots(
        1,
        3,
        figsize=(fig_w_mm * MM, fig_h_mm * MM),
        width_ratios=[1.15, 1.15, 1.0],
        layout="constrained",
    )
    fig.get_layout_engine().set(w_pad=0.03, h_pad=0.02, wspace=0.06)

    panel_a(axes[0], by_type, order, colours, xlim)
    panel_b(axes[1], medians, order, colours, (0, max(medians.values()) * 1.25))
    panel_c(axes[2], values, xlim)

    handles = [
        plt.Line2D(
            [], [], marker="o", linestyle="", markersize=4, color=colours[n], label=n
        )
        for n in sorted(by_type)
    ]
    handles.append(plt.Line2D([], [], color=COHORT_COLOUR, label="whole cohort"))
    fig.legend(
        handles=handles,
        loc="outside lower center",
        ncol=6,
        frameon=False,
        handletextpad=0.4,
        columnspacing=1.2,
    )
    fig.savefig(out, dpi=dpi)
    plt.close(fig)


if __name__ == "__main__":
    by_type, values = load(DATA)
    build(by_type, values, OUT, FIG_W_MM, FIG_H_MM, DPI)
    print(f"wrote {OUT}")
