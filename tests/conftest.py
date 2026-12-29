# Shared fixtures. The core trick: Blender's 'bpy' module is not importable outside Blender, so we inject a mock into
# sys.modules before any test imports the addon code
# IMPORTANT: The bpy mock must be installed at module level, because pytest imports test modules during collection - BEFORE any fixture runs. If the mock
# were only in a fixture, 'from blender_autosave_pro.core import ...' would fail with ModuleNotFoundError: No module named 'bpy'

import sys
from unittest.mock import MagicMock

import pytest


class _FakePropertyGroup:
    """Real class (not Mock) so subclasses have __annotations__."""


class _FakeAddonPreferences:
    """Real class (not Mock) so subclasses have __annotations__."""

    bl_idname = ""


class _FakePanel:
    """Real class (not mock) so AUTOSAVE_PT_ProjectPanel has real methods."""


def _make_fake_bpy():
    fake = MagicMock()
    fake.data.filepath = ""
    fake.app.timers.is_registered.return_value = False
    fake.context.preferences.addons = MagicMock()
    fake.context.preferences.addons.get.return_value = None
    fake.context.scene = MagicMock()
    fake.types.PropertyGroup = _FakePropertyGroup
    fake.types.AddonPreferences = _FakeAddonPreferences
    fake.types.Panel = _FakePanel
    return fake


if "bpy" not in sys.modules:
    sys.modules["bpy"] = _make_fake_bpy()


@pytest.fixture(autouse=True)
def mock_bpy():
    """Reset the module-level bpy mock before every test."""
    fake = sys.modules["bpy"]
    fake.reset_mock()
    fake.data.filepath = ""
    fake.app.timers.is_registered.return_value = False
    fake.context.preferences.addons = MagicMock()
    fake.context.preferences.addons.get.return_value = None
    fake.context.scene = MagicMock()
    fake.types.PropertyGroup = _FakePropertyGroup
    fake.types.AddonPreferences = _FakeAddonPreferences
    fake.types.Panel = _FakePanel
    yield fake
