# Headless test script. Run with:
#   blender --background --python-exit-code 1 --python tests/blender/test_addon.py
#
# Inside blender there is no pytest available. We will use a small assert-based test runner instead. Failures exit non-zero so the
# CI job fails accordingly

import os
import sys
import traceback

import bpy

# Add the repository root to sys.path so `import blender_autosave_pro` resolves to the checkout,
# not to Blender's addons folder. This makes the test self-contained: no manual installation needed.
_REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

# Ensure _version.py exists - setuptools-scm generates it during build,
# but for direct source checkouts we need a placeholder
_version_file = os.path.join(_REPO_ROOT, "blender_autosave_pro", "_version.py")
if not os.path.exists(_version_file):
    with open(_version_file, "w") as f:
        f.write('version = "0.0.0"\n')


def test_addon_enables():
    """The addon registers without errors."""
    bpy.ops.preferences.addon_enable(module="blender_autosave_pro")
    assert "blender_autosave_pro" in bpy.context.preferences.addons, \
        "Addon not found after enable"


def test_preferences_accessible():
    """Addon preferences are reachable after enable."""
    addon = bpy.context.preferences.addons["blender_autosave_pro"]
    assert addon.preferences is not None


def test_project_settings_attached_to_scene():
    """Per-project settings are attached to the Scene datablock."""
    scene = bpy.context.scene
    assert hasattr(scene, "autosave_project_settings"), \
        "Scene is missing autosave_project_settings"


def test_timer_registered():
    """The autosave timer is running after enable."""
    from blender_autosave_pro import _manager
    assert bpy.app.timers.is_registered(_manager._timer_callback_ref), \
        "Timer not registered after addon_enable"


def test_addon_disables_cleanly():
    """Disabling unregisters without errors."""
    bpy.ops.preferences.addon_disable(module="blender_autosave_pro")
    assert "blender_autosave_pro" not in bpy.context.preferences.addons


# ======================================================
# Minimal runner – no pytest in Blender's bundled Python
# ======================================================

def _run_all():
    tests = [obj for name, obj in globals().items()
             if name.startswith("test_") and callable(obj)]
    failures = 0
    for test in tests:
        try:
            test()
            print(f"PASS: {test.__name__}")
        except Exception:
            failures += 1
            print(f"FAIL: {test.__name__}")
            traceback.print_exc()
    print(f"\n{len(tests) - failures}/{len(tests)} tests passed.")
    return failures


if __name__ == "__main__":
    sys.exit(1 if _run_all() else 0)