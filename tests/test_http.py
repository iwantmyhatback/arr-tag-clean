"""Tests for ArrClient — requests.Session mocked via unittest.mock."""

from unittest.mock import MagicMock, patch

import pytest
import requests

from arr_tool.http import ArrClient


def _make_client():
    return ArrClient(base_url="http://host:7878", api_key="testkey")


def test_get_sets_api_key_header():
    with patch("arr_tool.http.requests.Session") as mock_session_cls:
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session
        mock_response = MagicMock()
        mock_response.json.return_value = []
        mock_session.get.return_value = mock_response
        client = ArrClient(base_url="http://host:7878", api_key="testkey")
        client.get("movie")
        mock_session.headers.update.assert_called_once_with({"X-Api-Key": "testkey"})


def test_get_constructs_correct_url():
    with patch("arr_tool.http.requests.Session") as mock_session_cls:
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session
        mock_response = MagicMock()
        mock_response.json.return_value = []
        mock_session.get.return_value = mock_response
        client = ArrClient(base_url="http://host:7878/", api_key="k")
        client.get("movie")
        call_url = mock_session.get.call_args[0][0]
        assert call_url == "http://host:7878/api/v3/movie"


def test_get_calls_raise_for_status():
    with patch("arr_tool.http.requests.Session") as mock_session_cls:
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session
        mock_response = MagicMock()
        mock_response.json.return_value = {}
        mock_session.get.return_value = mock_response
        client = ArrClient(base_url="http://host:7878", api_key="k")
        client.get("system/status")
        mock_response.raise_for_status.assert_called_once()


def test_get_raises_on_http_error():
    with patch("arr_tool.http.requests.Session") as mock_session_cls:
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.HTTPError("404")
        mock_session.get.return_value = mock_response
        client = ArrClient(base_url="http://host:7878", api_key="k")
        with pytest.raises(requests.HTTPError):
            client.get("movie")


def test_put_constructs_correct_url():
    with patch("arr_tool.http.requests.Session") as mock_session_cls:
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session
        mock_response = MagicMock()
        mock_response.json.return_value = {}
        mock_session.put.return_value = mock_response
        client = ArrClient(base_url="http://host:7878", api_key="k")
        client.put("movie/editor", {"movieIds": [1], "tags": [2], "applyTags": "remove"})
        call_url = mock_session.put.call_args[0][0]
        assert call_url == "http://host:7878/api/v3/movie/editor"


def test_put_sends_body_as_json():
    with patch("arr_tool.http.requests.Session") as mock_session_cls:
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session
        mock_response = MagicMock()
        mock_response.json.return_value = {}
        mock_session.put.return_value = mock_response
        client = ArrClient(base_url="http://host:7878", api_key="k")
        body = {"movieIds": [10, 13], "tags": [1], "applyTags": "remove"}
        client.put("movie/editor", body)
        mock_session.put.assert_called_once()
        call_kwargs = mock_session.put.call_args[1]
        assert call_kwargs["json"] == body


def test_put_calls_raise_for_status():
    with patch("arr_tool.http.requests.Session") as mock_session_cls:
        mock_session = MagicMock()
        mock_session_cls.return_value = mock_session
        mock_response = MagicMock()
        mock_response.json.return_value = {}
        mock_session.put.return_value = mock_response
        client = ArrClient(base_url="http://host:7878", api_key="k")
        client.put("movie/editor", {})
        mock_response.raise_for_status.assert_called_once()
