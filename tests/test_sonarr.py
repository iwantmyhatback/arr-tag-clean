"""Tests for SonarrProvider — HTTP mocked via unittest.mock."""

from unittest.mock import MagicMock

from arr_tool.http import ArrClient
from arr_tool.providers.sonarr import SonarrProvider

_TAGS = [
    {"id": 1, "label": "missing"},
    {"id": 2, "label": "unwanted"},
]

_SERIES = [
    {"id": 20, "title": "Series A", "tags": [1]},
    {"id": 21, "title": "Series B", "tags": [2]},
    {"id": 22, "title": "Series C", "tags": [1, 2]},
    {"id": 23, "title": "Series D", "tags": []},
]


def _make_provider():
    client = MagicMock(spec=ArrClient)
    return SonarrProvider(client), client


def test_get_tag_id_found():
    provider, client = _make_provider()
    client.get.return_value = _TAGS
    assert provider.get_tag_id("missing") == 1


def test_get_tag_id_case_insensitive():
    provider, client = _make_provider()
    client.get.return_value = _TAGS
    assert provider.get_tag_id("MISSING") == 1
    assert provider.get_tag_id("Missing") == 1


def test_get_tag_id_not_found():
    provider, client = _make_provider()
    client.get.return_value = _TAGS
    assert provider.get_tag_id("nonexistent") is None


def test_get_tag_id_empty_list():
    provider, client = _make_provider()
    client.get.return_value = []
    assert provider.get_tag_id("missing") is None


def test_get_tag_id_calls_tag_endpoint():
    provider, client = _make_provider()
    client.get.return_value = _TAGS
    provider.get_tag_id("missing")
    client.get.assert_called_once_with("tag")


def test_get_tagged_returns_matching_ids():
    provider, client = _make_provider()
    client.get.return_value = _SERIES
    items = provider.get_tagged(1)
    assert [i.item_id for i in items] == [20, 22]


def test_get_tagged_no_matches():
    provider, client = _make_provider()
    client.get.return_value = _SERIES
    assert provider.get_tagged(99) == []


def test_get_tagged_empty_library():
    provider, client = _make_provider()
    client.get.return_value = []
    assert provider.get_tagged(1) == []


def test_get_tagged_label_is_series_title():
    provider, client = _make_provider()
    client.get.return_value = _SERIES
    items = provider.get_tagged(1)
    assert items[0].label == "Series A"


def test_get_tagged_calls_series_endpoint():
    provider, client = _make_provider()
    client.get.return_value = _SERIES
    provider.get_tagged(1)
    client.get.assert_called_once_with("series")


def test_remove_tag_calls_correct_endpoint_and_payload():
    provider, client = _make_provider()
    provider.remove_tag([20, 22], 1)
    client.put.assert_called_once_with(
        "series/editor",
        {"seriesIds": [20, 22], "tags": [1], "applyTags": "remove"},
    )
