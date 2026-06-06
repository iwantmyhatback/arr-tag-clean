"""Tests for RadarrProvider — HTTP mocked via unittest.mock."""

from unittest.mock import MagicMock

from arr_tool.http import ArrClient
from arr_tool.providers.radarr import RadarrProvider

_TAGS = [
    {"id": 1, "label": "missing"},
    {"id": 2, "label": "unwanted"},
]

_MOVIES = [
    {"id": 10, "title": "Movie A", "year": 2000, "tags": [1, 2]},
    {"id": 11, "title": "Movie B", "year": 2001, "tags": [2]},
    {"id": 12, "title": "Movie C", "year": 2002, "tags": []},
    {"id": 13, "title": "Movie D", "year": 2003, "tags": [1]},
]


def _make_provider():
    client = MagicMock(spec=ArrClient)
    return RadarrProvider(client), client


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
    client.get.return_value = _MOVIES
    items = provider.get_tagged(1)
    assert [i.item_id for i in items] == [10, 13]


def test_get_tagged_no_matches():
    provider, client = _make_provider()
    client.get.return_value = _MOVIES
    assert provider.get_tagged(99) == []


def test_get_tagged_empty_library():
    provider, client = _make_provider()
    client.get.return_value = []
    assert provider.get_tagged(1) == []


def test_get_tagged_label_format():
    provider, client = _make_provider()
    client.get.return_value = _MOVIES
    items = provider.get_tagged(1)
    assert items[0].label == "Movie A (2000)"


def test_get_tagged_calls_movie_endpoint():
    provider, client = _make_provider()
    client.get.return_value = _MOVIES
    provider.get_tagged(1)
    client.get.assert_called_once_with("movie")


def test_remove_tag_calls_correct_endpoint_and_payload():
    provider, client = _make_provider()
    provider.remove_tag([10, 13], 1)
    client.put.assert_called_once_with(
        "movie/editor",
        {"movieIds": [10, 13], "tags": [1], "applyTags": "remove"},
    )
