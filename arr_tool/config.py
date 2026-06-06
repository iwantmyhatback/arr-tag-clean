"""Load and validate provider config from a JSON file."""

import json
import sys
from pathlib import Path

DEFAULT_CONFIG_PATH = "config/config.json"

_REQUIRED_KEYS = {"URL", "API_KEY"}


def load_config(path: str = DEFAULT_CONFIG_PATH) -> dict:
    """Load config JSON; return dict of provider -> {URL, API_KEY}.

    Prints an error and exits 1 on any failure.
    """
    config_path = Path(path)
    if not config_path.exists():
        print(f"Error: config file not found: {config_path}", file=sys.stderr)
        sys.exit(1)

    try:
        with config_path.open() as f:
            data = json.load(f)
    except json.JSONDecodeError as exc:
        print(f"Error: config file is not valid JSON: {exc}", file=sys.stderr)
        sys.exit(1)

    if not isinstance(data, dict):
        print(
            "Error: config file must be a JSON object mapping provider names "
            "to {URL, API_KEY} blocks",
            file=sys.stderr,
        )
        sys.exit(1)

    return data


def get_provider_config(config: dict, provider_name: str) -> dict:
    """Return the {URL, API_KEY} block for provider_name (case-insensitive).

    Prints an error and exits 1 if the provider or required keys are missing.
    """
    key = provider_name.upper()
    block = config.get(key)
    if block is None:
        available = ", ".join(sorted(config.keys()))
        print(
            f"Error: provider '{provider_name}' not found in config "
            f"(available: {available})",
            file=sys.stderr,
        )
        sys.exit(1)

    if not isinstance(block, dict):
        print(
            f"Error: config for '{key}' must be an object with URL and API_KEY",
            file=sys.stderr,
        )
        sys.exit(1)

    missing = _REQUIRED_KEYS - set(block.keys())
    if missing:
        print(
            f"Error: config for '{key}' is missing required keys: "
            + ", ".join(sorted(missing)),
            file=sys.stderr,
        )
        sys.exit(1)

    return block
