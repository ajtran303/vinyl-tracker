#!/usr/bin/env python3
"""Generate visualization charts from analysis data."""

import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns


# Dark theme colors
COLORS = {
    "background": "#1a1a1a",
    "text": "#f0f0f0",
    "accent": "#9b59b6",
    "accent2": "#8e44ad",
    "grid": "#333333",
    "bars": ["#9b59b6", "#8e44ad", "#7d3c98", "#6c3483", "#5b2c6f", "#4a235a", "#3d1f47"],
}


def setup_dark_theme():
    """Configure matplotlib/seaborn for dark theme."""
    plt.style.use("dark_background")
    sns.set_theme(style="darkgrid", palette="dark")
    plt.rcParams.update({
        "figure.facecolor": COLORS["background"],
        "axes.facecolor": COLORS["background"],
        "axes.edgecolor": COLORS["grid"],
        "axes.labelcolor": COLORS["text"],
        "text.color": COLORS["text"],
        "xtick.color": COLORS["text"],
        "ytick.color": COLORS["text"],
        "grid.color": COLORS["grid"],
        "font.family": "monospace",
    })


def load_analysis() -> dict:
    """Load analysis data from JSON file."""
    data_path = Path(__file__).parent.parent / "data" / "analysis.json"
    if not data_path.exists():
        print("Error: analysis.json not found.")
        print("Please run analyze.py first.")
        sys.exit(1)

    with open(data_path, encoding="utf-8") as f:
        return json.load(f)


def create_decades_chart(by_decade: dict, output_dir: Path):
    """Create bar chart showing distribution by decade."""
    fig, ax = plt.subplots(figsize=(10, 6))

    decades = list(by_decade.keys())
    counts = [by_decade[d]["count"] for d in decades]

    bars = ax.bar(decades, counts, color=COLORS["accent"], edgecolor=COLORS["accent2"], linewidth=1.5)

    # Add count labels on bars
    for bar, count in zip(bars, counts):
        height = bar.get_height()
        ax.annotate(
            str(count),
            xy=(bar.get_x() + bar.get_width() / 2, height),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight="bold",
            color=COLORS["text"],
        )

    ax.set_xlabel("Decade", fontsize=12)
    ax.set_ylabel("Records", fontsize=12)
    ax.set_title("Records by Decade", fontsize=16, fontweight="bold", pad=20)

    # Clean up
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / "decades.png", dpi=150, facecolor=COLORS["background"])
    plt.close()
    print("  Created decades.png")


def create_genres_radar(by_genre: dict, output_dir: Path):
    """Create radar/spider chart for top 6 genres."""
    # Get top 6 genres
    genres = list(by_genre.keys())[:6]
    if len(genres) < 3:
        print("  Skipping genres.png (need at least 3 genres)")
        return

    values = [by_genre[g]["percent"] for g in genres]

    # Normalize to 0-1 scale
    max_val = max(values) if values else 1
    values_norm = [v / max_val for v in values]

    # Close the polygon
    values_norm += values_norm[:1]
    genres_plot = genres + genres[:1]

    # Create radar chart
    angles = np.linspace(0, 2 * np.pi, len(genres), endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    ax.set_facecolor(COLORS["background"])

    # Plot
    ax.plot(angles, values_norm, "o-", linewidth=2, color=COLORS["accent"])
    ax.fill(angles, values_norm, alpha=0.25, color=COLORS["accent"])

    # Labels
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(genres, size=10)

    # Style
    ax.set_ylim(0, 1)
    ax.set_yticks([0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["25%", "50%", "75%", "100%"], size=8, color=COLORS["text"])
    ax.grid(color=COLORS["grid"], alpha=0.5)

    plt.title("Genre Distribution", fontsize=16, fontweight="bold", pad=20, color=COLORS["text"])

    plt.tight_layout()
    plt.savefig(output_dir / "genres.png", dpi=150, facecolor=COLORS["background"])
    plt.close()
    print("  Created genres.png")


def create_labels_chart(by_label: dict, output_dir: Path):
    """Create horizontal bar chart for top 10 labels."""
    fig, ax = plt.subplots(figsize=(10, 8))

    labels = list(by_label.keys())[:10]
    counts = [by_label[l]["count"] for l in labels]

    # Reverse for horizontal bar (top at top)
    labels = labels[::-1]
    counts = counts[::-1]

    # Create gradient colors
    n_bars = len(labels)
    colors = sns.color_palette("Purples_r", n_bars)

    bars = ax.barh(labels, counts, color=colors, edgecolor=COLORS["accent2"], linewidth=1)

    # Add count labels
    for bar, count in zip(bars, counts):
        width = bar.get_width()
        ax.annotate(
            str(count),
            xy=(width, bar.get_y() + bar.get_height() / 2),
            xytext=(5, 0),
            textcoords="offset points",
            ha="left",
            va="center",
            fontsize=10,
            color=COLORS["text"],
        )

    ax.set_xlabel("Records", fontsize=12)
    ax.set_title("Top Labels", fontsize=16, fontweight="bold", pad=20)

    # Clean up
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="x", alpha=0.3)

    plt.tight_layout()
    plt.savefig(output_dir / "labels.png", dpi=150, facecolor=COLORS["background"])
    plt.close()
    print("  Created labels.png")


def create_timeline_chart(analysis: dict, output_dir: Path):
    """Create scatter/strip plot showing release year distribution."""
    # Load collection to get individual release years
    collection_path = Path(__file__).parent.parent / "data" / "collection.json"
    if not collection_path.exists():
        print("  Skipping timeline.png (collection.json not found)")
        return

    with open(collection_path, encoding="utf-8") as f:
        collection = json.load(f)

    releases = collection.get("releases", [])
    years = [r["year"] for r in releases if r.get("year")]

    if not years:
        print("  Skipping timeline.png (no year data)")
        return

    # Get genres for coloring
    genres = []
    for r in releases:
        if r.get("year"):
            g = r.get("genres", ["Other"])
            genres.append(g[0] if g else "Other")

    fig, ax = plt.subplots(figsize=(12, 6))

    # Create jittered y-values
    np.random.seed(42)
    jitter = np.random.uniform(-0.4, 0.4, len(years))

    # Get unique genres and assign colors
    unique_genres = list(set(genres))
    palette = sns.color_palette("husl", len(unique_genres))
    genre_colors = {g: palette[i] for i, g in enumerate(unique_genres)}
    colors = [genre_colors[g] for g in genres]

    # Plot
    ax.scatter(years, jitter, c=colors, alpha=0.7, s=50, edgecolors=COLORS["text"], linewidths=0.5)

    # Style
    ax.set_xlabel("Release Year", fontsize=12)
    ax.set_ylabel("")
    ax.set_yticks([])
    ax.set_title("Release Year Distribution", fontsize=16, fontweight="bold", pad=20)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.grid(axis="x", alpha=0.3)

    # Add legend if not too many genres
    if len(unique_genres) <= 8:
        handles = [plt.scatter([], [], c=[genre_colors[g]], label=g, s=50) for g in unique_genres]
        ax.legend(handles=handles, loc="upper left", framealpha=0.8, fontsize=9)

    plt.tight_layout()
    plt.savefig(output_dir / "timeline.png", dpi=150, facecolor=COLORS["background"])
    plt.close()
    print("  Created timeline.png")


def main():
    analysis = load_analysis()

    # Setup output directory
    output_dir = Path(__file__).parent.parent / "output" / "charts"
    output_dir.mkdir(parents=True, exist_ok=True)

    print("Generating charts...")

    # Setup theme
    setup_dark_theme()

    # Generate all charts
    create_decades_chart(analysis.get("by_decade", {}), output_dir)
    create_genres_radar(analysis.get("by_genre", {}), output_dir)
    create_labels_chart(analysis.get("by_label", {}), output_dir)
    create_timeline_chart(analysis, output_dir)

    print(f"\nAll charts saved to {output_dir}/")


if __name__ == "__main__":
    main()
