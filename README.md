# Vinyl Tracker

A CLI tool that analyzes your Discogs vinyl collection and generates visualizations + a shareable taste profile card.

## Features

- Fetch and cache your Discogs collection locally
- Calculate statistics by decade, genre, style, label, country, and artist
- Generate dark-themed visualizations
- Create a shareable profile card image (1200x630, optimized for social media)
- Determine your "collector type" based on your collection

## Requirements

- Python 3.14+
- Discogs account with a personal access token

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/vinyl-tracker.git
cd vinyl-tracker

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
```

Edit `.env` with your credentials:

```
DISCOGS_TOKEN=your_token_here
DISCOGS_USERNAME=your_username_here
```

## Getting a Discogs Token

1. Log in to [Discogs](https://www.discogs.com)
2. Go to [Settings > Developers](https://www.discogs.com/settings/developers)
3. Click "Generate new token"
4. Copy the token to your `.env` file

## Usage

Run scripts sequentially:

```bash
# 1. Fetch your collection from Discogs
python scripts/fetch_collection.py

# 2. Analyze the collection
python scripts/analyze.py

# 3. Generate charts
python scripts/visualize.py

# 4. Generate profile card
python scripts/profile_card.py
```

Or run all at once:

```bash
python scripts/fetch_collection.py && python scripts/analyze.py && python scripts/visualize.py && python scripts/profile_card.py
```

## Output

```
output/
├── charts/
│   ├── decades.png    # Records by decade
│   ├── genres.png     # Genre radar chart
│   ├── labels.png     # Top 10 labels
│   └── timeline.png   # Release year distribution
└── profile.png        # Shareable profile card
```

## Collector Types

Based on your collection, you'll be assigned one or more collector types:

| Type                   | Criteria                                                             |
| ---------------------- | -------------------------------------------------------------------- |
| Goth Archivist         | 50%+ styles in gothic rock, darkwave, post-punk, coldwave, deathrock |
| Industrial Militant    | 50%+ styles in industrial, EBM, electro-industrial                   |
| Shoegaze Gazer         | 50%+ styles in shoegaze, dream pop, ethereal                         |
| New Wave Devotee       | 50%+ styles in new wave, synth-pop, minimal synth                    |
| 80s Purist             | 60%+ releases from 1980-1989                                         |
| 70s Connoisseur        | 50%+ releases from 1970-1979                                         |
| Vinyl Archaeologist    | Average release year ≤ 1985                                          |
| Modern Resurrectionist | 50%+ releases from 2010+ but vintage styles                          |
| Label Loyalist         | 25%+ releases from a single label                                    |
| Completionist          | Average of 3+ records per artist                                     |
| Genre Fluid            | No single genre exceeds 25%                                          |
| Eclectic Crate Digger  | Default (none of the above)                                          |

## License

MIT
