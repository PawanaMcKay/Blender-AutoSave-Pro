# Unit tests for AutoSaveManager - happy path plus core branches

import time
from unittest.mock import MagicMock

import pytest

from blender_autosave_pro.core import AutoSaveManager

@pytest.fixture
def manager():
    return AutoSaveManager()

@pytest.fixture
def fake_prefs():
    """A minimal stand-in for Addon-Preferences"""
    prefs = MagicMock()
    prefs.use_global_settings = True
    prefs.interval_minutes = 5
    prefs.save_to_new_file = False
    prefs.save_directory = ""
    return prefs

@pytest.fixture
def registered_addon(mock_bpy, fake_prefs):
    """Wire the mock bpy so _get_preferences() returns fake_prefs."""
    addon = MagicMock()
    addon.preferences = fake_prefs
    mock_bpy.context.preferences.addons.get.return_value = addon
    return fake_prefs


# =========================
# Happy path: in-place save
# =========================

def test_maybe_save_performs_inplace_save_after_interval(
        mock_bpy, manager, registered_addon
):
    """After the interval has elapsed, save_mainfile is called once."""
    mock_bpy.data.filepath = "/tmp/project.blend"
    registered_addon.interval_minutes = 5

    # Pretend last save was 10 minutes ago
    manager._last_save_time = time.time() - 600

    manager._maybe_save()

    mock_bpy.ops.wm.save_mainfile.assert_called_once()

def test_maybe_save_skips_when_interval_not_elapsed(
    mock_bpy, manager, registered_addon
):
    """Before the interval has elapsed, no save happens."""
    mock_bpy.data.filepath = "/tmp/project.blend"
    registered_addon.interval_minutes = 5
    
    manager._last_save_time = time.time()  # just saved
    
    manager._maybe_save()
    
    mock_bpy.ops.wm.save_mainfile.assert_not_called()


def test_maybe_save_skips_when_no_file_open(
    mock_bpy, manager, registered_addon
):
    """No open file means nothing to save."""
    mock_bpy.data.filepath = ""
    
    manager._maybe_save()
    
    mock_bpy.ops.wm.save_mainfile.assert_not_called()


# ============================
# Happy path: save as new file
# ============================

def test_maybe_save_creates_timestamped_copy(
    mock_bpy, manager, registered_addon
):
    """When save_to_new_file is True, save_as_mainfile is called with
    copy=True and a timestamped filename next to the original."""
    mock_bpy.data.filepath = "/tmp/project.blend"
    registered_addon.save_to_new_file = True
    registered_addon.save_directory = ""
    manager._last_save_time = time.time() - 600
    
    manager._maybe_save()
    
    mock_bpy.ops.wm.save_as_mainfile.assert_called_once()
    kwargs = mock_bpy.ops.wm.save_as_mainfile.call_args.kwargs
    assert kwargs["copy"] is True
    assert kwargs["filepath"].startswith("/tmp/project_autosave_")
    assert kwargs["filepath"].endswith(".blend")


# ================
# Scope resolution
# ================

def test_get_active_settings_uses_global_when_scope_is_global(
    mock_bpy, manager, registered_addon
):
    registered_addon.use_global_settings = True
    assert manager._get_active_settings() is registered_addon


def test_get_active_settings_uses_project_when_scope_is_project(
    mock_bpy, manager, registered_addon
):
    registered_addon.use_global_settings = False
    project_settings = MagicMock()
    mock_bpy.context.scene.autosave_project_settings = project_settings
    
    assert manager._get_active_settings() is project_settings


def test_get_active_settings_returns_none_without_addon(
    mock_bpy, manager
):
    mock_bpy.context.preferences.addons.get.return_value = None
    assert manager._get_active_settings() is None


# ===============
# Timer lifecycle
# ===============

def test_register_timer(mock_bpy, manager):
    mock_bpy.app.timers.is_registered.return_value = False
    manager.register()
    mock_bpy.app.timers.register.assert_called_once()
    # Verify persistent=True is passed (critical for File > Open survival)
    assert mock_bpy.app.timers.register.call_args.kwargs["persistent"] is True


def test_unregister_timer(mock_bpy, manager):
    mock_bpy.app.timers.is_registered.return_value = True
    manager.unregister()
    mock_bpy.app.timers.unregister.assert_called_once()


# ==============
# Error handling
# ==============

def test_save_failure_is_caught_and_logged(
    mock_bpy, manager, registered_addon, capsys
):
    """A failing save op should not raise – it is logged instead."""
    mock_bpy.data.filepath = "/tmp/project.blend"
    mock_bpy.ops.wm.save_mainfile.side_effect = RuntimeError("disk full")
    manager._last_save_time = time.time() - 600
    
    manager._maybe_save()  # must not raise
    
    captured = capsys.readouterr()
    assert "Save failed" in captured.out
    assert "disk full" in captured.out