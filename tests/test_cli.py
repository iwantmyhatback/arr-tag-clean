"""Tests for CLI — providers and HTTP mocked via unittest.mock."""

import sys
from unittest.mock import MagicMock, patch

import pytest
import requests

from arr_tool.cli import main
from arr_tool.models import TaggedItem
from arr_tool.providers.radarr import RadarrProvider

_ITEMS = [
    TaggedItem(provider="radarr", item_id=10, label="Movie A (2000)"),
    TaggedItem(provider="radarr", item_id=13, label="Movie D (2003)"),
]


def _run(*args):
    """Invoke main() with argv and return the exit code."""
    with patch.object(sys, "argv", ["arr-tag-clean", *args]):
        with pytest.raises(SystemExit) as exc_info:
            main()
    return exc_info.value.code


def _mock_provider(tag_id=1, items=None):
    p = MagicMock(spec=RadarrProvider)
    p.get_tag_id.return_value = tag_id
    p.get_tagged.return_value = _ITEMS if items is None else items
    return p


def test_dry_run_lists_items_exits_0(capsys):
    provider = _mock_provider()
    with patch("arr_tool.cli._build_provider", return_value=provider):
        code = _run("clean-tag", "--tag", "missing", "--config", "fake.json")
    assert code == 0
    out = capsys.readouterr().out
    assert "Movie A (2000)" in out
    assert "2 item(s)" in out
    provider.remove_tag.assert_not_called()


def test_execute_removes_tag_exits_0(capsys):
    provider = _mock_provider()
    with patch("arr_tool.cli._build_provider", return_value=provider):
        code = _run("clean-tag", "--tag", "missing", "--execute", "--config", "fake.json")
    assert code == 0
    provider.remove_tag.assert_called_once_with([10, 13], 1)
    assert "removed" in capsys.readouterr().out


def test_confirm_yes_removes(capsys):
    provider = _mock_provider()
    with patch("arr_tool.cli._build_provider", return_value=provider):
        with patch("sys.stdin.isatty", return_value=True):
            with patch("builtins.input", return_value="y"):
                code = _run("clean-tag", "--tag", "missing", "--confirm", "--config", "fake.json")
    assert code == 0
    provider.remove_tag.assert_called_once()


def test_confirm_no_skips_removal(capsys):
    provider = _mock_provider()
    with patch("arr_tool.cli._build_provider", return_value=provider):
        with patch("sys.stdin.isatty", return_value=True):
            with patch("builtins.input", return_value="n"):
                code = _run("clean-tag", "--tag", "missing", "--confirm", "--config", "fake.json")
    assert code == 0
    provider.remove_tag.assert_not_called()


def test_confirm_non_tty_declines():
    provider = _mock_provider()
    with patch("arr_tool.cli._build_provider", return_value=provider):
        with patch("sys.stdin.isatty", return_value=False):
            code = _run("clean-tag", "--tag", "missing", "--confirm", "--config", "fake.json")
    assert code == 0
    provider.remove_tag.assert_not_called()


def test_unknown_provider_exits_1(capsys):
    code = _run("clean-tag", "--provider", "plex", "--tag", "missing", "--config", "fake.json")
    assert code == 1
    assert "unknown provider" in capsys.readouterr().err


def test_tag_not_found_exits_1(capsys):
    provider = _mock_provider(tag_id=None)
    with patch("arr_tool.cli._build_provider", return_value=provider):
        code = _run("clean-tag", "--tag", "nosuch", "--config", "fake.json")
    assert code == 1
    assert "not found" in capsys.readouterr().err


def test_no_items_exits_0(capsys):
    provider = _mock_provider(items=[])
    with patch("arr_tool.cli._build_provider", return_value=provider):
        code = _run("clean-tag", "--tag", "missing", "--config", "fake.json")
    assert code == 0
    assert "No items" in capsys.readouterr().out


def test_connection_error_exits_1(capsys):
    provider = _mock_provider()
    provider.test_connection.side_effect = requests.RequestException("timeout")
    with patch("arr_tool.cli._build_provider", return_value=provider):
        code = _run("clean-tag", "--tag", "missing", "--config", "fake.json")
    assert code == 1
    assert "Error connecting" in capsys.readouterr().err


def test_tag_fetch_error_exits_1(capsys):
    provider = _mock_provider()
    provider.get_tag_id.side_effect = requests.RequestException("timeout")
    with patch("arr_tool.cli._build_provider", return_value=provider):
        code = _run("clean-tag", "--tag", "missing", "--config", "fake.json")
    assert code == 1


def test_library_fetch_error_exits_1(capsys):
    provider = _mock_provider()
    provider.get_tagged.side_effect = requests.RequestException("timeout")
    with patch("arr_tool.cli._build_provider", return_value=provider):
        code = _run("clean-tag", "--tag", "missing", "--config", "fake.json")
    assert code == 1


def test_remove_error_exits_1(capsys):
    provider = _mock_provider()
    provider.remove_tag.side_effect = requests.RequestException("timeout")
    with patch("arr_tool.cli._build_provider", return_value=provider):
        code = _run("clean-tag", "--tag", "missing", "--execute", "--config", "fake.json")
    assert code == 1


def test_sonarr_provider_routes_correctly(capsys):
    from arr_tool.providers.sonarr import SonarrProvider
    provider = MagicMock(spec=SonarrProvider)
    provider.get_tag_id.return_value = 3
    provider.get_tagged.return_value = [
        TaggedItem(provider="sonarr", item_id=20, label="Series A"),
    ]
    with patch("arr_tool.cli._build_provider", return_value=provider) as mock_build:
        code = _run(
            "clean-tag", "--provider", "sonarr", "--tag", "missing", "--config", "fake.json"
        )
    assert code == 0
    mock_build.assert_called_once_with("sonarr", "fake.json")
    assert "Series A" in capsys.readouterr().out
