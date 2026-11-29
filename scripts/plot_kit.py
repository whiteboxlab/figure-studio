#!/usr/bin/env python3
"""Dual crisp sans-serif publication styling utilities (Crisp Sapphire & Journal Bright) for Mode 3 Matplotlib charts."""

from __future__ import annotations

from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib import font_manager

PALETTES = {
    "sapphire": {
        "primary": "#1E5AA8",
        "primary_soft": "#D8E8FC",
        "amber": "#C27018",
        "amber_soft": "#FBE7C6",
        "emerald": "#177A5A",
        "emerald_soft": "#CEEFE0",
        "red": "#C2383B",
        "red_soft": "#FAD5D6",
        "purple": "#5E43B3",
        "purple_soft": "#E3DAF9",
        "slate": "#64748B",
        "slate_soft": "#E8EEF5",
        "ink": "#0F172A",
        "sub_ink": "#334155",
        "grid": "#E2E8F0",
        "spine": "#94A3B8",
    },
    "journal": {
        "primary": "#1864A8",
        "primary_soft": "#D9ECFA",
        "amber": "#CC7712",
        "amber_soft": "#FDEAC7",
        "emerald": "#16825B",
        "emerald_soft": "#D1F0E3",
        "red": "#CA3E34",
        "red_soft": "#FCD6D2",
        "purple": "#6C46B8",
        "purple_soft": "#E6D9FA",
        "slate": "#6B7280",
        "slate_soft": "#ECEFF4",
        "ink": "#111827",
        "sub_ink": "#334155",
        "grid": "#E5E7EB",
        "spine": "#9BA6B5",
    },
}

# Convenient color dictionaries (plus backward-compatible aliases)
SAPPHIRE = PALETTES["sapphire"]
JOURNAL = PALETTES["journal"]
OXFORD = {
    "steel": SAPPHIRE["primary"],
    "steel_soft": SAPPHIRE["primary_soft"],
    "ochre": SAPPHIRE["amber"],
    "ochre_soft": SAPPHIRE["amber_soft"],
    "sage": SAPPHIRE["emerald"],
    "sage_soft": SAPPHIRE["emerald_soft"],
    "brick": SAPPHIRE["red"],
    "brick_soft": SAPPHIRE["red_soft"],
    "purple": SAPPHIRE["purple"],
    "purple_soft": SAPPHIRE["purple_soft"],
    "slate": SAPPHIRE["slate"],
    "slate_soft": SAPPHIRE["slate_soft"],
    "ink": SAPPHIRE["ink"],
    "sub_ink": SAPPHIRE["sub_ink"],
    "grid": SAPPHIRE["grid"],
    "spine": SAPPHIRE["spine"],
}

SERIES_COLORS = [
    SAPPHIRE["primary"],
    SAPPHIRE["amber"],
    SAPPHIRE["emerald"],
    SAPPHIRE["red"],
    SAPPHIRE["purple"],
    SAPPHIRE["slate"],
]

SERIES_LINESTYLES = ["-", "--", "-.", ":", "-", "--"]
SERIES_MARKERS = ["o", "s", "^", "D", "v", "P"]


def get_palette(theme: str = "sapphire") -> dict[str, str]:
    return PALETTES.get(theme.lower(), SAPPHIRE)


def _resolve_sans_fonts() -> list[str]:
    available = {f.name for f in font_manager.fontManager.ttflist}
    preferred = [
        "Inter",
        "Microsoft YaHei",
        "PingFang SC",
        "Noto Sans CJK SC",
        "SimHei",
        "Segoe UI",
        "DejaVu Sans",
        "Arial",
    ]
    chosen = [name for name in preferred if name in available]
    return chosen or ["DejaVu Sans", "Arial"]


def apply_style(theme: str = "sapphire", base_font_size: float = 10.5) -> dict[str, str]:
    """Apply either 'sapphire' (Crisp Sapphire) or 'journal' (Journal Bright) sans-serif publication theme."""
    pal = get_palette(theme)
    fonts = _resolve_sans_fonts()
    series = [pal["primary"], pal["amber"], pal["emerald"], pal["red"], pal["purple"], pal["slate"]]
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": fonts,
        "axes.unicode_minus": False,
        "svg.fonttype": "none",  # Keep editable <text> inside SVG output
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "savefig.facecolor": "#FFFFFF",
        "savefig.edgecolor": "#FFFFFF",
        "axes.edgecolor": pal["spine"],
        "axes.linewidth": 1.0,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": pal["grid"],
        "grid.linewidth": 0.8,
        "grid.linestyle": "-",
        "axes.labelcolor": pal["ink"],
        "axes.titlecolor": pal["ink"],
        "axes.titlesize": base_font_size + 1.5,
        "axes.titleweight": "bold",
        "axes.labelsize": base_font_size + 0.5,
        "axes.labelweight": "bold",
        "xtick.color": pal["sub_ink"],
        "ytick.color": pal["sub_ink"],
        "xtick.labelsize": base_font_size - 0.5,
        "ytick.labelsize": base_font_size - 0.5,
        "legend.frameon": False,
        "legend.fontsize": base_font_size - 0.5,
        "axes.prop_cycle": mpl.cycler(color=series),
        "lines.linewidth": 2.1,
        "lines.markersize": 5.5,
    })
    return pal


def apply_oxford_style(base_font_size: float = 10.5) -> None:
    """Alias kept for backward compatibility; applies Crisp Sapphire publication theme."""
    apply_style("sapphire", base_font_size=base_font_size)


def add_panel_badge(ax, badge: str, title: str, pad: float = 10.0) -> None:
    """Place a clean flush-left academic panel header like '(a) Throughput Scaling'."""
    ax.set_title(f"{badge}  {title}", loc="left", pad=pad, fontsize=11.5, fontweight="bold", color=OXFORD["ink"])


def save_publication_figure(fig, svg_path: str | Path, png_path: str | Path, dpi: int = 300) -> None:
    svg_p = Path(svg_path)
    png_p = Path(png_path)
    svg_p.parent.mkdir(parents=True, exist_ok=True)
    png_p.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(svg_p, format="svg", bbox_inches="tight", pad_inches=0.18, facecolor="#FFFFFF")
    fig.savefig(png_p, format="png", dpi=dpi, bbox_inches="tight", pad_inches=0.18, facecolor="#FFFFFF")
    plt.close(fig)
