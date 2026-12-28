# Shared fixtures. The core trick: Blender's 'bpy' module is not importable outside Blender, so we inject a mock into
# sys.modules before any test imports the addon code
# IMPORTANT: The bpy mock must be installed at module level, because pytest imports test modules during collection - BEFORE any fixture runs. If the mock
# were only in a fixture, 'from blender_autosave_pro.core import ...' would fail with ModuleNotFoundError: No module named 'bpy'

import sys
from unittest.mock import MagicMock

import pytest

# ==========================================================
# Module level bpy mock (runs once, at conftest import time)
# ==========================================================


class _FakePrefs:
    """Minimal stand-in for bpy.context.preferences"""

    def __init__(self):
        self.addons = {}


class _FakeContext:
    def __init__(self):
        self.preferences = _FakePrefs()
        self.scene = MagicMock()


class _FakeApp:
    def __init__(self):
        self.timers = MagicMock()
        self.timers.is_registered.return_value = False


def _make_fake_bpy():
    fake = MagicMock()
    fake.data.filepath = ""
    fake.context = _FakeContext()
    fake.app = _FakeApp()
    return fake


# Only install the mock if bpy is not already available
# (i.e. not running inside Blender).
if "bpy" not in sys.modules:
    sys.modules["bpy"] = _make_fake_bpy()


# =============================================
# Per-test fixture (resets state between tests)
# =============================================


@pytest.fixture(autouse=True)
def mock_bpy():
    """Reset the module-level bpy mock before every test

    The mock itself is installed at module level (see above), but we reset its state here, so tests do not leak into each other
    """
    fake = _make_fake_bpy()
    sys.modules["bpy"] = fake
    yield fake
