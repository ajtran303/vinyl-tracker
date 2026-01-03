#!/usr/bin/env python3
"""Analyze collection data and determine collector type."""

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path


def load_collection() -> dict:
    """Load collection data from JSON file."""
    data_path = Path(__file__).parent.parent / "data" / "collection.json"
    if not data_path.exists():
        print("Error: collection.json not found.")
        print("Please run fetch_collection.py first.")
        sys.exit(1)

    with open(data_path, encoding="utf-8") as f:
        return json.load(f)


def calculate_overview(releases: list) -> dict:
    """Calculate overview statistics."""
    years = [r["year"] for r in releases if r["year"]]

    return {
        "total_records": len(releases),
        "year_range": [min(years), max(years)] if years else None,
        "average_year": round(sum(years) / len(years)) if years else None,
    }


def calculate_by_decade(releases: list) -> dict:
    """Calculate distribution by decade."""
    decades = Counter()
    for r in releases:
        if r["year"]:
            decade = (r["year"] // 10) * 10
            decade_label = f"{decade}s"
            decades[decade_label] += 1

    total = len(releases)
    result = {}
    for decade in sorted(decades.keys()):
        count = decades[decade]
        result[decade] = {
            "count": count,
            "percent": round(count / total * 100, 1) if total else 0,
        }
    return result


def calculate_by_field(releases: list, field: str, top_n: int = None) -> dict:
    """Calculate distribution by a list field (genres, styles)."""
    counts = Counter()
    for r in releases:
        for item in r.get(field, []):
            counts[item] += 1

    total = sum(counts.values())
    result = {}
    items = counts.most_common(top_n) if top_n else counts.most_common()
    for item, count in items:
        result[item] = {
            "count": count,
            "percent": round(count / total * 100, 1) if total else 0,
        }
    return result


def calculate_by_label(releases: list, top_n: int = 10) -> dict:
    """Calculate distribution by label."""
    counts = Counter()
    for r in releases:
        for label in r.get("labels", []):
            name = label.get("name", "Unknown")
            counts[name] += 1

    total = sum(counts.values())
    result = {}
    for label, count in counts.most_common(top_n):
        result[label] = {
            "count": count,
            "percent": round(count / total * 100, 1) if total else 0,
        }
    return result


def calculate_by_artist(releases: list) -> dict:
    """Calculate distribution by artist."""
    counts = Counter()
    for r in releases:
        artist = r.get("artist", "Unknown")
        counts[artist] += 1

    total = len(releases)
    result = {
        "top_10": {},
        "completionist_candidates": {},
    }

    for artist, count in counts.most_common(10):
        result["top_10"][artist] = {
            "count": count,
            "percent": round(count / total * 100, 1) if total else 0,
        }

    for artist, count in counts.items():
        if count >= 3:
            result["completionist_candidates"][artist] = count

    result["average_per_artist"] = round(total / len(counts), 2) if counts else 0

    return result


def determine_collector_type(releases: list, by_artist: dict) -> str:
    """Determine collector type based on rules."""
    total = len(releases)
    if total == 0:
        return "Eclectic Crate Digger"

    # Normalize styles to lowercase for matching
    style_counts = {}
    for r in releases:
        for style in r.get("styles", []):
            style_lower = style.lower()
            style_counts[style_lower] = style_counts.get(style_lower, 0) + 1

    total_style_assignments = sum(style_counts.values())

    def style_percent(style_list: list) -> float:
        """Calculate percentage of releases matching any style in list."""
        matching = sum(style_counts.get(s.lower(), 0) for s in style_list)
        return (matching / total_style_assignments * 100) if total_style_assignments else 0

    def decade_percent(start_year: int, end_year: int) -> float:
        count = sum(1 for r in releases if r.get("year") and start_year <= r["year"] <= end_year)
        return (count / total * 100) if total else 0

    def is_modern_resurrectionist() -> bool:
        modern_count = sum(1 for r in releases if r.get("year") and r["year"] >= 2010)
        if modern_count / total < 0.5:
            return False
        vintage_styles = ["post-punk", "gothic rock", "darkwave", "new wave", "synth-pop",
                         "coldwave", "industrial", "shoegaze", "dream pop"]
        vintage_style_count = sum(style_counts.get(s, 0) for s in vintage_styles)
        return vintage_style_count / total_style_assignments > 0.5 if total_style_assignments else False

    types = []

    # Check in order per SPEC
    goth_styles = ["gothic rock", "darkwave", "post-punk", "coldwave", "deathrock"]
    if style_percent(goth_styles) >= 50:
        types.append("Goth Archivist")

    industrial_styles = ["industrial", "ebm", "electro-industrial"]
    if style_percent(industrial_styles) >= 50:
        types.append("Industrial Militant")

    shoegaze_styles = ["shoegaze", "dream pop", "ethereal"]
    if style_percent(shoegaze_styles) >= 50:
        types.append("Shoegaze Gazer")

    newwave_styles = ["new wave", "synth-pop", "minimal synth", "minimal wave"]
    if style_percent(newwave_styles) >= 50:
        types.append("New Wave Devotee")

    if decade_percent(1980, 1989) >= 60:
        types.append("80s Purist")

    if decade_percent(1970, 1979) >= 50:
        types.append("70s Connoisseur")

    years = [r["year"] for r in releases if r.get("year")]
    avg_year = sum(years) / len(years) if years else 2000
    if avg_year <= 1985:
        types.append("Vinyl Archaeologist")

    if is_modern_resurrectionist():
        types.append("Modern Resurrectionist")

    # Label Loyalist: 25%+ from single label
    label_counts = {}
    for r in releases:
        for label in r.get("labels", []):
            name = label.get("name", "Unknown")
            label_counts[name] = label_counts.get(name, 0) + 1
    if label_counts:
        max_label_count = max(label_counts.values())
        if max_label_count / total >= 0.25:
            types.append("Label Loyalist")

    # Completionist: average 3+ records per artist
    if by_artist.get("average_per_artist", 0) >= 3:
        types.append("Completionist")

    # Genre Fluid: no single genre exceeds 25%
    genre_counts = {}
    for r in releases:
        for genre in r.get("genres", []):
            genre_counts[genre] = genre_counts.get(genre, 0) + 1
    total_genre_assignments = sum(genre_counts.values())
    if genre_counts and total_genre_assignments:
        max_genre_percent = max(genre_counts.values()) / total_genre_assignments * 100
        if max_genre_percent < 25:
            types.append("Genre Fluid")

    # Return top 2 combined or fallback
    if not types:
        return "Eclectic Crate Digger"
    elif len(types) == 1:
        return types[0]
    else:
        return f"{types[0]} / {types[1]}"


def main():
    collection = load_collection()
    releases = collection.get("releases", [])

    if not releases:
        print("Error: No releases found in collection.")
        sys.exit(1)

    print(f"Analyzing {len(releases)} releases...")

    # Calculate all statistics
    overview = calculate_overview(releases)
    by_decade = calculate_by_decade(releases)
    by_genre = calculate_by_field(releases, "genres")
    by_style = calculate_by_field(releases, "styles")
    by_label = calculate_by_label(releases)
    by_artist = calculate_by_artist(releases)

    # Determine collector type
    collector_type = determine_collector_type(releases, by_artist)

    # Build output
    analysis = {
        "analyzed_at": datetime.now(timezone.utc).isoformat(),
        "username": collection.get("username", "Unknown"),
        "overview": overview,
        "by_decade": by_decade,
        "by_genre": by_genre,
        "by_style": by_style,
        "by_label": by_label,
        "by_artist": by_artist,
        "collector_type": collector_type,
    }

    # Save to file
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(exist_ok=True)
    output_path = data_dir / "analysis.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(analysis, f, indent=2, ensure_ascii=False)

    # Print summary
    print(f"\n{'=' * 50}")
    print(f"Collection Analysis for {collection.get('username', 'Unknown')}")
    print(f"{'=' * 50}")

    print(f"\nOverview:")
    print(f"  Total records: {overview['total_records']}")
    if overview["year_range"]:
        print(f"  Year range: {overview['year_range'][0]} - {overview['year_range'][1]}")
    if overview["average_year"]:
        print(f"  Average year: {overview['average_year']}")

    print(f"\nBy Decade:")
    for decade, data in by_decade.items():
        bar = "#" * (data["count"] // 2)
        print(f"  {decade}: {data['count']:3d} ({data['percent']:5.1f}%) {bar}")

    print(f"\nTop Genres:")
    for i, (genre, data) in enumerate(list(by_genre.items())[:5], 1):
        print(f"  {i}. {genre}: {data['count']} ({data['percent']:.1f}%)")

    print(f"\nTop Styles:")
    for i, (style, data) in enumerate(list(by_style.items())[:5], 1):
        print(f"  {i}. {style}: {data['count']} ({data['percent']:.1f}%)")

    print(f"\nTop Labels:")
    for i, (label, data) in enumerate(list(by_label.items())[:5], 1):
        print(f"  {i}. {label}: {data['count']}")

    print(f"\n{'=' * 50}")
    print(f"Collector Type: {collector_type}")
    print(f"{'=' * 50}")

    print(f"\nSaved analysis to {output_path}")


if __name__ == "__main__":
    main()
