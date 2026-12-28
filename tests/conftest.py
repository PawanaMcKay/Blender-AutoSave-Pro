# Shared fixtures. The core trick: Blender's 'bpy' module is not importable outside Blender, so we inject a mock into
# sys.modules before any test imports the addon code

import sys
from unittest.mock import MagicMock

import pytest

@pytest.fixture(autouse=True)
def mock_bpy(monkeypatch):
    """Provides a fresh MagicMock for 'bpy' for every test.
    
    The mock is autouse so all tests get a clean bpy. 'monkeypatch' is used to restore sys.modules
    after each test, preventing cross-test pollution
    """
    fake_bpy = MagicMock()

    # Sensible defaults so addon code doesn't trip on attribute lookups
    fake_bpy.data.filepath = ""
    fake_bpy.context.preferences.addons = {}
    fake_bpy.context.scene = MagicMock()
    fake_bpy.context.scene.autosave_project_settings = MagicMock()

    # bpy.app.timers is checked with is_registered() - default to False
    fake_bpy.app.timers.is_registered.return_value = False
    monkeypatch.setitem(sys.modules, "bpy", fake_bpy)
    yield fake_bpy