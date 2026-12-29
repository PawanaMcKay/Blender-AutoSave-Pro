# The panel is UI code, but its draw() method is just logic:
# it calls layout.prop(...) and layout.label(...). We can capture
# those calls by passing a MagicMock as layout.

from unittest.mock import MagicMock

import pytest

from blender_autosave_pro.properties import AUTOSAVE_PT_ProjectPanel


@pytest.fixture
def panel():
    p = AUTOSAVE_PT_ProjectPanel()
    p.layout = MagicMock()
    return p


@pytest.fixture
def mock_context():
    ctx = MagicMock()
    ctx.preferences.addons.get.return_value = None
    ctx.scene.autosave_project_settings = MagicMock()
    return ctx


def _make_prefs(use_global):
    prefs = MagicMock()
    prefs.use_global_settings = use_global
    return prefs


# ============================================================
# Global scope active → panel shows a hint, no editable fields
# ============================================================


def test_panel_shows_hint_when_global_scope(panel, mock_context):
    addon = MagicMock()
    addon.preferences = _make_prefs(use_global=True)
    mock_context.preferences.addons.get.return_value = addon

    panel.draw(mock_context)

    panel.layout.label.assert_called_once()
    assert "global" in panel.layout.label.call_args.kwargs.get("text", "").lower()
    # No editable props
    panel.layout.prop.assert_not_called()


# ==================================================
# Project scope active → panel shows editable fields
# ==================================================


def test_panel_shows_fields_when_project_scope(panel, mock_context):
    addon = MagicMock()
    addon.preferences = _make_prefs(use_global=False)
    mock_context.preferences.addons.get.return_value = addon

    panel.draw(mock_context)

    # All three fields must be drawn
    assert panel.layout.prop.call_count == 3
    field_names = [c.args[1] for c in panel.layout.prop.call_args_list]
    assert "interval_minutes" in field_names
    assert "save_to_new_file" in field_names
    assert "save_directory" in field_names


# ====================================================
# Addon not registered → fall through to project scope
# ====================================================


def test_panel_falls_back_to_project_scope_without_addon(panel, mock_context):
    """If the addon isn't registered (edge case), draw the fields
    anyway rather than crashing."""
    mock_context.preferences.addons.get.return_value = None

    panel.draw(mock_context)

    assert panel.layout.prop.call_count == 3


# ============
# Banner Tests
# ============


def test_panel_hides_update_banner_when_platform_managed(panel, mock_context, monkeypatch):
    """Platform-managed addons must not show update banner."""
    import blender_autosave_pro.preferences as prefs_module

    monkeypatch.setattr(prefs_module.updater, "_platform_managed", lambda: True)

    addon = MagicMock()
    addon.preferences = _make_prefs(use_global=True)
    mock_context.preferences.addons.get.return_value = addon

    # Simulate an update being available
    panel._update_available = ("v0.0.2", (0, 0, 2))

    panel.draw(mock_context)

    # Banner should NOT be drawn
    # (layout.box().label should not contain "Update available")
    for call in panel.layout.box.return_value.label.class_args_list:
        assert "Update available" not in str(call)
