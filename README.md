# arr-tag-clean

CLI tool that finds Radarr movies or Sonarr series carrying a named tag and removes it from all matching items.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install requests pytest
```

Create `config/config.json` (see Config section below).

## Config

```json
{
  "RADARR": {"URL": "http://host:7878", "API_KEY": "your-api-key"},
  "SONARR": {"URL": "http://host:8989", "API_KEY": "your-api-key"}
}
```

## Usage

```bash
# Dry-run: list all Radarr movies with the "missing" tag
.venv/bin/python3 main.py clean-tag --provider radarr --tag "missing"

# Prompt before removing
.venv/bin/python3 main.py clean-tag --provider radarr --tag "missing" --confirm

# Remove immediately
.venv/bin/python3 main.py clean-tag --provider sonarr --tag "missing" --execute
```

Tag matching is case-insensitive. Default provider is `radarr`.

## Tests

```bash
.venv/bin/pytest tests/ -v
```

No live server required.
