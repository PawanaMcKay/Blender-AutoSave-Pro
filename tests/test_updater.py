# Tests for the update checker. Network calls are mocked;
# We verify parsing, comparison, caching, and threading behaviour

import json
import time
from unittest.mock import MagicMock, patch

import pytest

from blender_autosave_pro import updater

# ==============
# _parse_version
# ==============


@pytest.mark.parametrize(
    "tag,expected",
    [
        ("v0.0.1", (0, 0, 1)),
        ("v1.2.3", (1, 2, 3)),
        ("v2.0", (2, 0, 0)),
        ("0.5.0", (0, 5, 0)),  # without leading v
        ("v1.2.3.dev4", (1, 2, 3)),  # dev suffix stripped
        ("v1.2.3+gabc", (1, 2, 3)),  # local suffix stripped
    ],
)
def test_parse_version(tag, expected):
    assert updater._parse_version(tag) == expected


def test_parse_version_empty():
    """An empty or garbage tag must not raise."""
    assert updater._parse_version("") == (0, 0, 0)
    assert updater._parse_version("garbage") == (0, 0, 0)


# ====================================
# check_for_update - HTTP layer mocked
# ====================================


def _fake_response(payload):
    """Build a context-manager mock for urllib.request.urlopen."""
    resp = MagicMock()
    resp.read.return_value = json.dumps(payload).encode("utf-8")
    resp.__enter__.return_value = resp
    return resp


def test_check_for_update_returns_newer():
    fake = _fake_response({"tag_name": "v0.0.2"})
    with patch("urllib.request.urlopen", return_value=fake):
        result = updater.check_for_update((0, 0, 1))
    assert result == ("v0.0.2", (0, 0, 2))


def test_check_for_update_returns_none_when_same():
    fake = _fake_response({"tag_name": "v0.0.1"})
    with patch("urllib.request.urlopen", return_value=fake):
        result = updater.check_for_update((0, 0, 1))
    assert result is None


def test_check_for_update_returns_none_when_older():
    fake = _fake_response({"tag_name": "v0.0.1"})
    with patch("urllib.request.urlopen", return_value=fake):
        result = updater.check_for_update((0, 0, 2))
    assert result is None


def test_check_for_update_handles_network_error():
    with patch("urllib.request.urlopen", side_effect=OSError("offline")):
        result = updater.check_for_update((0, 0, 1))
    assert result is None


def test_check_for_update_handles_invalid_json():
    resp = MagicMock()
    resp.read.return_value = b"not json"
    resp.__enter__.return_value = resp
    with patch("urllib.request.urlopen", return_value=resp):
        result = updater.check_for_update((0, 0, 1))
    assert result is None


# ================
# Cache read/write
# ================


def test_cache_roundtrip(tmp_path, monkeypatch):
    cache_file = tmp_path / "update_cache.json"
    monkeypatch.setattr(updater, "_cache_file", str(cache_file))

    updater._write_cache({"last_check": 123, "result": ["v0.0.2", [0, 0, 2]]})
    loaded = updater._read_cache()
    assert loaded["last_check"] == 123


def test_cache_missing_file_returns_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(updater, "_cache_file", str(tmp_path / "missing.json"))
    assert updater._read_cache() == {}


def test_cache_corrupt_file_returns_empty(tmp_path, monkeypatch):
    path = tmp_path / "corrupt.json"
    path.write_text("not json at all")
    monkeypatch.setattr(updater, "_cache_file", str(path))
    assert updater._read_cache() == {}


# =======================================
# check_in_background – threading + cache
# =======================================


def test_background_check_uses_cache_when_fresh(tmp_path, monkeypatch):
    """If the cache is fresh (< CHECK_INTERVAL_DAYS old), the network
    must NOT be hit - the cached result is delivered synchronously."""
    cache_file = tmp_path / "cache.json"
    monkeypatch.setattr(updater, "_cache_file", str(cache_file))
    updater._write_cache(
        {
            "last_check": time.time(),
            "result": ["v0.0.2", [0, 0, 2]],
        }
    )

    called = []
    with patch("urllib.request.urlopen") as mock_url:
        updater.check_in_background((0, 0, 1), called.append)
        mock_url.assert_not_called()

    # _read_cache normalizes back to tuples
    assert called == [("v0.0.2", (0, 0, 2))]


def test_background_check_requests_network_when_cache_stale(tmp_path, monkeypatch):
    """A stale cache triggers a real (mocked) network call."""
    cache_file = tmp_path / "cache.json"
    monkeypatch.setattr(updater, "_cache_file", str(cache_file))
    # Write a very old cache entry
    updater._write_cache({"last_check": 0, "result": None})

    fake = _fake_response({"tag_name": "v0.0.2"})
    results = []

    with patch("urllib.request.urlopen", return_value=fake) as mock_url:
        updater.check_in_background((0, 0, 1), results.append)
        # The worker runs in a daemon thread; give it time to finish
        deadline = time.time() + 2
        while not results and time.time() < deadline:
            time.sleep(0.01)

    assert len(results) == 1
    assert results[0] == ("v0.0.2", (0, 0, 2))
    mock_url.assert_called_once()


def test_background_check_writes_cache_after_network(tmp_path, monkeypatch):
    """After a successful network check, the cache is populated."""
    cache_file = tmp_path / "cache.json"
    monkeypatch.setattr(updater, "_cache_file", str(cache_file))
    updater._write_cache({"last_check": 0, "result": None})

    fake = _fake_response({"tag_name": "v0.0.2"})
    results = []

    with patch("urllib.request.urlopen", return_value=fake):
        updater.check_in_background((0, 0, 1), results.append)
        deadline = time.time() + 2
        while not results and time.time() < deadline:
            time.sleep(0.01)

    cache = updater._read_cache()
    assert cache["result"] == ("v0.0.2", (0, 0, 2))
    assert cache["last_check"] > 0


def test_write_cache_swallows_errors(tmp_path, monkeypatch):
    """A failing write must not raise – the update check is best-effort."""
    # Point the cache at an impossible path (a directory that exists
    # but where opening a file with that name will fail)
    monkeypatch.setattr(updater, "_cache_file", str(tmp_path))  # a directory

    updater._write_cache({"last_check": 0, "result": None})  # must not raise


# ====================================
# Test for Blender Extensions Platform
# ====================================


def test_platform_managed_detects_platform_install(monkeypatch):
    """When __package__ starts with 'bl_ext', platform-managed is True"""
    import blender_autosave_pro.updater as updater_module

    monkeypatch.setattr(updater_module, "__package__", "bl_ext.blender_org.autosave_pro")
    assert updater_module._platform_managed() is True


def test_platform_managed_false_for_github_install(monkeypatch):
    """When __package__ is the plain module name, platform-managed is False."""
    import blender_autosave_pro.updater as updater_module

    monkeypatch.setattr(updater_module, "__package__", "blender_autosave_pro")
    assert updater_module._platform_managed() is False


def test_check_in_background_skips_when_platform_managed(monkeypatch):
    """Platform-managed addons must not hit GitHub API."""
    import blender_autosave_pro.updater as updater_module

    monkeypatch.setattr(updater_module, "__package__", "bl_ext.blender_org.autosave_pro")

    called = []
    with patch("urllib.request.urlopen") as mock_url:
        updater_module.check_in_background((0, 0, 1), called.append)
        mock_url.assert_not_called()

    # Callback should not have been called either
    assert called == []
