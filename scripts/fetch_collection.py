#!/usr/bin/env python3
"""Fetch user's Discogs collection and cache locally."""

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import discogs_client
from dotenv import load_dotenv


def get_env_or_exit(key: str) -> str:
    """Get environment variable or exit with instructions."""
    value = os.getenv(key)
    if not value:
        print(f"Error: {key} not found in environment.")
        print("\nPlease create a .env file with:")
        print("  DISCOGS_TOKEN=your_token_here")
        print("  DISCOGS_USERNAME=your_username_here")
        print("\nTo get a Discogs token:")
        print("  1. Go to https://www.discogs.com/settings/developers")
        print("  2. Click 'Generate new token'")
        sys.exit(1)
    return value


def extract_release_data(item) -> dict:
    """Extract relevant data from a collection item."""
    basic_info = item.data.get("basic_information", {})

    # Extract labels
    labels = []
    for label in basic_info.get("labels", []):
        labels.append({
            "name": label.get("name", "Unknown"),
            "catno": label.get("catno", ""),
        })

    # Extract formats
    formats = []
    for fmt in basic_info.get("formats", []):
        formats.append({
            "name": fmt.get("name", ""),
            "descriptions": fmt.get("descriptions", []),
        })

    release_id = basic_info.get("id", item.data.get("id", 0))

    return {
        "id": release_id,
        "title": basic_info.get("title", "Unknown"),
        "artist": ", ".join(a.get("name", "") for a in basic_info.get("artists", [])),
        "year": basic_info.get("year") or None,
        "genres": basic_info.get("genres", []),
        "styles": basic_info.get("styles", []),
        "labels": labels,
        "formats": formats,
        "date_added": item.data.get("date_added", ""),
        "rating": item.data.get("rating", 0),
    }


def main():
    # Load environment
    load_dotenv()
    token = get_env_or_exit("DISCOGS_TOKEN")
    username = get_env_or_exit("DISCOGS_USERNAME")

    # Initialize client
    client = discogs_client.Client(
        "VinylTracker/1.0",
        user_token=token,
    )

    # Get user
    try:
        user = client.user(username)
        collection = user.collection_folders[0]  # "All" folder
    except discogs_client.exceptions.HTTPError as e:
        if e.status_code == 401:
            print("Error: Invalid Discogs token. Please check your DISCOGS_TOKEN.")
        elif e.status_code == 404:
            print(f"Error: User '{username}' not found.")
        else:
            print(f"Error: Discogs API error: {e}")
        sys.exit(1)

    # Fetch collection with pagination
    releases = []
    page = 1
    total_pages = None

    print(f"Fetching collection for {username}...")

    while True:
        try:
            items = collection.releases
            if total_pages is None:
                total_pages = items.pages
                print(f"Found {items.count} records across {total_pages} page(s)")

            if page > total_pages:
                break

            print(f"Fetching page {page}/{total_pages}...")

            for item in items.page(page):
                release_data = extract_release_data(item)
                releases.append(release_data)

            page += 1

            if page <= total_pages:
                time.sleep(0.5)

        except discogs_client.exceptions.HTTPError as e:
            if e.status_code == 429:
                print("Rate limited, waiting 60 seconds...")
                time.sleep(60)
                continue
            raise

    # Build output
    output = {
        "username": username,
        "fetched_at": datetime.now(timezone.utc).isoformat(),
        "total_records": len(releases),
        "releases": releases,
    }

    # Save to file
    data_dir = Path(__file__).parent.parent / "data"
    data_dir.mkdir(exist_ok=True)
    output_path = data_dir / "collection.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\nSaved {len(releases)} records to {output_path}")
    print(f"Fetched at: {output['fetched_at']}")

    # Print summary
    if releases:
        years = [r["year"] for r in releases if r["year"]]
        if years:
            print(f"Year range: {min(years)} - {max(years)}")

        genres = {}
        for r in releases:
            for g in r.get("genres", []):
                genres[g] = genres.get(g, 0) + 1
        if genres:
            top_genres = sorted(genres.items(), key=lambda x: -x[1])[:3]
            print(f"Top genres: {', '.join(g[0] for g in top_genres)}")


if __name__ == "__main__":
    main()
