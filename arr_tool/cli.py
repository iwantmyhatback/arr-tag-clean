"""CLI entry point for arr-tag-clean."""

import argparse
import sys

import requests

from arr_tool.config import DEFAULT_CONFIG_PATH, get_provider_config, load_config
from arr_tool.http import ArrClient
from arr_tool.providers.radarr import RadarrProvider
from arr_tool.providers.sonarr import SonarrProvider

_PROVIDERS = {
    "radarr": RadarrProvider,
    "sonarr": SonarrProvider,
}


def _build_provider(name: str, config_path: str):
    """Construct and return the named provider, exiting cleanly on bad config."""
    config = load_config(config_path)
    block = get_provider_config(config, name)
    client = ArrClient(base_url=block["URL"], api_key=block["API_KEY"])
    return _PROVIDERS[name](client)


def _cmd_clean_tag(args: argparse.Namespace) -> int:
    provider_name = args.provider.lower()
    if provider_name not in _PROVIDERS:
        print(
            f"Error: unknown provider '{args.provider}'. "
            f"Available: {', '.join(sorted(_PROVIDERS))}",
            file=sys.stderr,
        )
        return 1

    provider = _build_provider(provider_name, args.config)

    try:
        provider.test_connection()
    except requests.RequestException as exc:
        print(f"Error connecting to {provider_name}: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: unexpected response from {provider_name}: {exc}", file=sys.stderr)
        return 1

    try:
        tag_id = provider.get_tag_id(args.tag)
    except requests.RequestException as exc:
        print(f"Error fetching tags from {provider_name}: {exc}", file=sys.stderr)
        return 1
    except (KeyError, ValueError) as exc:
        print(f"Error: unexpected response from {provider_name}: {exc!r}", file=sys.stderr)
        return 1

    if tag_id is None:
        print(f"Error: tag '{args.tag}' not found in {provider_name}.", file=sys.stderr)
        return 1

    try:
        items = provider.get_tagged(tag_id)
    except requests.RequestException as exc:
        print(f"Error fetching library from {provider_name}: {exc}", file=sys.stderr)
        return 1
    except (KeyError, ValueError) as exc:
        print(f"Error: unexpected response from {provider_name}: {exc!r}", file=sys.stderr)
        return 1

    if not items:
        print(f"No items found with tag '{args.tag}'.")
        return 0

    for item in items:
        print(f"  {item.label}")
    print(f"\n{len(items)} item(s) with tag '{args.tag}'.")

    if not args.confirm and not args.execute:
        return 0

    if args.confirm:
        if not sys.stdin.isatty():
            print("Not a TTY — declining removal.", file=sys.stderr)
            return 0
        answer = input(f"\nRemove tag '{args.tag}' from all items above? [y/N] ").strip().lower()
        if answer != "y":
            print("Removal cancelled.")
            return 0

    item_ids = [item.item_id for item in items]
    try:
        provider.remove_tag(item_ids, tag_id)
    except requests.RequestException as exc:
        print(f"Error removing tag: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: unexpected response from {provider_name}: {exc}", file=sys.stderr)
        return 1

    print(f"Tag '{args.tag}' removed from {len(item_ids)} item(s).")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="arr-tag-clean",
        description="Find *arr items with a given tag and remove it.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    clean_parser = subparsers.add_parser(
        "clean-tag",
        help="List (and optionally remove) items carrying a named tag.",
    )
    clean_parser.add_argument(
        "--provider",
        default="radarr",
        metavar="NAME",
        help=f"Which *arr provider to query, default radarr "
        f"(available: {', '.join(sorted(_PROVIDERS))}).",
    )
    clean_parser.add_argument(
        "--tag",
        required=True,
        metavar="NAME",
        help="Tag label to find and remove (case-insensitive).",
    )
    clean_parser.add_argument(
        "--config",
        default=DEFAULT_CONFIG_PATH,
        metavar="PATH",
        help=f"Path to config JSON (default: {DEFAULT_CONFIG_PATH}).",
    )

    action_group = clean_parser.add_mutually_exclusive_group()
    action_group.add_argument(
        "--confirm",
        action="store_true",
        help="Print list, prompt y/N, then remove if confirmed.",
    )
    action_group.add_argument(
        "--execute",
        action="store_true",
        help="Remove tag immediately without prompting.",
    )

    args = parser.parse_args()

    if args.command == "clean-tag":
        sys.exit(_cmd_clean_tag(args))
