# Lightweight update checker against GitHub Releases.
# Runs in a background thread, caches result, never auto-installs

import json
import os
import threading
import time
import urllib.request

import bpy

GITHUB_REPO = "PawanaMcKay/Blender-AutoSave-Pro"
CHECK_INTERVAL_DAYS = 7

_cache_file = os.path.join(
    bpy.utils.user_resource("CONFIG"),
    "autosave_pro_update.json",
)


def _read_cache():
    """Read the cache and normalize tuple types.

    JSON has no tuples, so we convert them back here to keep the API consistent with what _write_cache receives.
    """
    try:
        with open(_cache_file, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return {}
    # Restore tuples for the cached result
    result = data.get("result")
    if result is not None and len(result) == 2:
        tag, ver = result
        data["result"] = (tag, tuple(ver))
    return data


def _write_cache(data):
    try:
        os.makedirs(os.path.dirname(_cache_file), exist_ok=True)
        with open(_cache_file, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except Exception:
        pass


def _parse_version(tag: str) -> tuple:
    """'v0.0.1' -> (0, 0, 1)."""
    base = tag.lstrip("v").split("-")[0].split("+")[0]
    parts = [int(p) for p in base.split(".") if p.isdigit()]
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])


def check_for_update(current_version: tuple) -> tuple | None:
    """Delivers (latest_tag, latest_version_tuple), if newer, else None."""

    try:
        url = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        latest_tag = data.get("tag_name", "")
        latest_ver = _parse_version(latest_tag)
        if latest_ver > current_version:
            return (latest_tag, latest_ver)
    except Exception:
        pass
    return None


def check_in_background(current_version: tuple, on_result):
    """Executes check_for_update in a daemon thread; calls on_result(result)."""
    if _platform_managed():
        # Platform handles updates - skip self-check entirely
        return

    cache = _read_cache()
    last_check = cache.get("last_check", 0)
    if time.time() - last_check < CHECK_INTERVAL_DAYS * 86400:
        on_result(cache.get("result"))
        return

    def _worker():
        result = check_for_update(current_version)
        _write_cache({"last_check": time.time(), "result": result})
        on_result(result)

    threading.Thread(target=_worker, daemon=True).start()


def _platform_managed() -> bool:
    """True if the addon was installed via Blender Extensions Platform.
    
    Platform-installed addons have __package__ like 'bl_ext.blender_org.autosave_pro'.
    Blender handles updates itself for these - self-updating is disallowed
    """
    return __package__.startswith("bl_ext.")
