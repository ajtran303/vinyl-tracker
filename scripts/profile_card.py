#!/usr/bin/env python3
"""Generate shareable profile card image."""

import json
import sys
from io import BytesIO
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont


# Colors
COLORS = {
    "background": "#1a1a1a",
    "text": "#f0f0f0",
    "text_secondary": "#888888",
    "accent": "#9b59b6",
    "accent_dark": "#7d3c98",
    "divider": "#333333",
}


def hex_to_rgb(hex_color: str) -> tuple:
    """Convert hex color to RGB tuple."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def load_analysis() -> dict:
    """Load analysis data from JSON file."""
    data_path = Path(__file__).parent.parent / "data" / "analysis.json"
    if not data_path.exists():
        print("Error: analysis.json not found.")
        print("Please run analyze.py first.")
        sys.exit(1)

    with open(data_path, encoding="utf-8") as f:
        return json.load(f)


def get_font(size: int, bold: bool = False):
    """Get a font, falling back to default if needed."""
    # Try common system fonts
    font_names = [
        "/System/Library/Fonts/SFNSMono.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono.ttf",
        "C:/Windows/Fonts/consola.ttf",
    ]

    if bold:
        bold_fonts = [
            "/System/Library/Fonts/SFNSMono.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
            "C:/Windows/Fonts/consolab.ttf",
        ]
        font_names = bold_fonts + font_names

    for font_name in font_names:
        try:
            return ImageFont.truetype(font_name, size)
        except (OSError, IOError):
            continue

    # Fallback to default
    return ImageFont.load_default()


def create_mini_chart(by_decade: dict, width: int = 200, height: int = 120) -> Image.Image:
    """Create a mini decade bar chart."""
    fig, ax = plt.subplots(figsize=(width/100, height/100), dpi=100)

    decades = list(by_decade.keys())
    counts = [by_decade[d]["count"] for d in decades]

    # Simplify decade labels
    labels = [d[:4] for d in decades]

    bars = ax.bar(labels, counts, color=COLORS["accent"], edgecolor=COLORS["accent_dark"], linewidth=1)

    # Style
    ax.set_facecolor(COLORS["background"])
    fig.patch.set_facecolor(COLORS["background"])
    ax.tick_params(colors=COLORS["text_secondary"], labelsize=7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color(COLORS["divider"])
    ax.spines["left"].set_color(COLORS["divider"])

    plt.tight_layout(pad=0.5)

    # Convert to PIL Image
    buf = BytesIO()
    plt.savefig(buf, format="png", facecolor=COLORS["background"], dpi=100)
    plt.close()
    buf.seek(0)
    return Image.open(buf)


def main():
    analysis = load_analysis()

    # Dimensions
    width, height = 1200, 630

    # Create image
    img = Image.new("RGB", (width, height), hex_to_rgb(COLORS["background"]))
    draw = ImageDraw.Draw(img)

    # Fonts
    font_title = get_font(36, bold=True)
    font_large = get_font(28, bold=True)
    font_medium = get_font(20)
    font_small = get_font(16)
    font_accent = get_font(32, bold=True)

    # Layout constants
    padding = 50
    left_col_width = 280

    # Get data
    username = analysis.get("username", "Collector")
    overview = analysis.get("overview", {})
    by_decade = analysis.get("by_decade", {})
    by_genre = analysis.get("by_genre", {})
    collector_type = analysis.get("collector_type", "Eclectic Crate Digger")

    # Title
    title = f"{username}'s Vinyl Collection"
    draw.text((padding, padding), title, font=font_title, fill=hex_to_rgb(COLORS["text"]))

    # Mini chart (left side)
    chart_y = padding + 70
    if by_decade:
        mini_chart = create_mini_chart(by_decade, width=240, height=140)
        img.paste(mini_chart, (padding, chart_y))

    # Stats (right of chart)
    stats_x = padding + 280
    stats_y = chart_y

    # Total records
    total = overview.get("total_records", 0)
    draw.text((stats_x, stats_y), f"{total} Records", font=font_large, fill=hex_to_rgb(COLORS["text"]))
    stats_y += 45

    # Year range
    year_range = overview.get("year_range")
    if year_range:
        draw.text((stats_x, stats_y), f"Years: {year_range[0]} - {year_range[1]}", font=font_medium, fill=hex_to_rgb(COLORS["text_secondary"]))
        stats_y += 50

    # Top genres
    draw.text((stats_x, stats_y), "Top Genres:", font=font_medium, fill=hex_to_rgb(COLORS["text"]))
    stats_y += 30

    top_genres = list(by_genre.keys())[:3]
    for genre in top_genres:
        draw.text((stats_x + 10, stats_y), f"• {genre}", font=font_small, fill=hex_to_rgb(COLORS["text_secondary"]))
        stats_y += 25

    # Divider
    divider_y = height - 180
    draw.line(
        [(padding, divider_y), (width - padding, divider_y)],
        fill=hex_to_rgb(COLORS["divider"]),
        width=2
    )

    # Collector type (centered, below divider)
    type_y = divider_y + 40
    type_text = f'"{collector_type}"'

    # Get text width for centering
    bbox = draw.textbbox((0, 0), type_text, font=font_accent)
    text_width = bbox[2] - bbox[0]
    type_x = (width - text_width) // 2

    draw.text((type_x, type_y), type_text, font=font_accent, fill=hex_to_rgb(COLORS["accent"]))

    # Footer
    footer_y = height - padding - 20
    footer_text = "vinyl-tracker • 2025"
    bbox = draw.textbbox((0, 0), footer_text, font=font_small)
    footer_width = bbox[2] - bbox[0]
    draw.text(
        (width - padding - footer_width, footer_y),
        footer_text,
        font=font_small,
        fill=hex_to_rgb(COLORS["text_secondary"])
    )

    # Save
    output_dir = Path(__file__).parent.parent / "output"
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "profile.png"

    img.save(output_path, "PNG")
    print(f"Profile card saved to {output_path}")
    print(f"Dimensions: {width}x{height} (optimized for social sharing)")


if __name__ == "__main__":
    main()
