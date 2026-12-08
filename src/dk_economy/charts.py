"""Matplotlib charts, exported as PNG files."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # render to files without a display

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

DPI = 120


def source_note(tables: list[str], latest: pd.Period, retrieved: str) -> str:
    """Footer text: source, StatBank table(s), latest period in the data and retrieval date."""
    return (
        f"Source: Statistics Denmark, StatBank table {', '.join(tables)} | "
        f"data to {latest} | retrieved {retrieved}"
    )


def two_panel(
    top: pd.Series,
    bottom: pd.Series,
    *,
    title: str,
    top_label: str,
    bottom_label: str,
    path: Path,
    bottom_as_bars: bool,
    source: str,
) -> Path:
    """Level on top; growth or a second series below. Bars show growth, lines show levels."""
    fig, (ax_top, ax_bottom) = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    ax_top.plot(top.index.to_timestamp(), top.to_numpy(), marker="o", markersize=3)
    ax_top.set(title=title, ylabel=top_label)
    ax_top.grid(alpha=0.3)

    x = bottom.index.to_timestamp()
    if bottom_as_bars:
        colors = ["tab:green" if value >= 0 else "tab:red" for value in bottom.to_numpy()]
        width = 80 if bottom.index.freqstr.startswith("Q") else 25
        ax_bottom.bar(x, bottom.to_numpy(), width=width, color=colors)
        ax_bottom.axhline(0, color="black", linewidth=0.8)
        ax_bottom.text(
            0.01, 0.95, "red = negative growth", transform=ax_bottom.transAxes,
            ha="left", va="top", fontsize=8, color="tab:red",
        )
    else:
        ax_bottom.plot(x, bottom.to_numpy(), marker="o", markersize=3, color="tab:orange")
    ax_bottom.set(ylabel=bottom_label)
    ax_bottom.grid(alpha=0.3)

    fig.text(0.01, 0.005, source, fontsize=8, color="gray")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


def population_chart(
    total: pd.Series, shares: pd.DataFrame, *, title: str, path: Path, source: str
) -> Path:
    """Total population on top; stacked age-group shares below."""
    fig, (ax_top, ax_bottom) = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    ax_top.plot(total.index.to_timestamp(), total.to_numpy(), marker="o", markersize=3)
    ax_top.set(title=title, ylabel="persons")
    ax_top.grid(alpha=0.3)

    x = shares.index.to_timestamp()
    ax_bottom.stackplot(
        x,
        shares["0-14"].to_numpy(),
        shares["15-64"].to_numpy(),
        shares["65+"].to_numpy(),
        labels=["0-14 years", "15-64 years", "65+ years"],
        alpha=0.85,
    )
    ax_bottom.set(ylabel="share of population (%)", ylim=(0, 100))
    ax_bottom.legend(loc="lower left", fontsize=8)
    ax_bottom.grid(alpha=0.3)

    fig.text(0.01, 0.005, source, fontsize=8, color="gray")
    fig.tight_layout(rect=(0, 0.02, 1, 1))
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path
