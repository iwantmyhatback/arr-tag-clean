"""Tests for config loading and validation."""

import pytest

from arr_tool.config import DEFAULT_CONFIG_PATH, get_provider_config, load_config


def test_load_config_missing_file(tmp_path):
    with pytest.raises(SystemExit) as exc_info:
        load_config(str(tmp_path / "missing.json"))
    assert exc_info.value.code == 1


def test_load_config_invalid_json(tmp_path):
    p = tmp_path / "config.json"
    p.write_text("not json")
    with pytest.raises(SystemExit) as exc_info:
        load_config(str(p))
    assert exc_info.value.code == 1


def test_load_config_not_object(tmp_path):
    p = tmp_path / "config.json"
    p.write_text("[1, 2, 3]")
    with pytest.raises(SystemExit) as exc_info:
        load_config(str(p))
    assert exc_info.value.code == 1


def test_load_config_returns_dict(tmp_path):
    p = tmp_path / "config.json"
    p.write_text('{"RADARR": {"URL": "http://x", "API_KEY": "k"}}')
    result = load_config(str(p))
    assert result == {"RADARR": {"URL": "http://x", "API_KEY": "k"}}


def test_get_provider_config_found():
    config = {"RADARR": {"URL": "http://x", "API_KEY": "k"}}
    block = get_provider_config(config, "radarr")
    assert block == {"URL": "http://x", "API_KEY": "k"}


def test_get_provider_config_case_insensitive():
    config = {"RADARR": {"URL": "http://x", "API_KEY": "k"}}
    block = get_provider_config(config, "RADARR")
    assert block["URL"] == "http://x"


def test_get_provider_config_not_found():
    with pytest.raises(SystemExit) as exc_info:
        get_provider_config({}, "radarr")
    assert exc_info.value.code == 1


def test_get_provider_config_missing_key():
    config = {"RADARR": {"URL": "http://x"}}
    with pytest.raises(SystemExit) as exc_info:
        get_provider_config(config, "radarr")
    assert exc_info.value.code == 1


def test_get_provider_config_not_dict():
    config = {"RADARR": "string_value"}
    with pytest.raises(SystemExit) as exc_info:
        get_provider_config(config, "radarr")
    assert exc_info.value.code == 1


def test_default_config_path_constant():
    assert DEFAULT_CONFIG_PATH == "config/config.json"
