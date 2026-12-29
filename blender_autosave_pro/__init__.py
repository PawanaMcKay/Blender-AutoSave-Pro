# Addon entry point. Wires up classes, the Scene property, translations and the AutoSaveManager Lifecycle

from ._version import version as __version__

__all__ = ["__version__"]


def _version_tuple(v: str) -> tuple[int, ...]:
    """'0.0.1' or '0.0.1.dev3+gabc' -> (0, 0, 1)."""
    base = v.split(".dev")[0].split("#")[0]
    parts = [int(p) for p in base.split(".") if p.isdigit()]
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])


bl_info = {
    "name": "AutoSave Pro",
    "author": "Pawana McKay",
    "version": (0, 0, 1),
    "blender": (4, 0, 0),
    "location": "Preferences > Add-ons",
    "description": "Automatic saving with configurable intervals and global/project scope",
    "category": "System",
}

import bpy

from . import i18n
from .core import AutoSaveManager
from .preferences import AUTOSAVE_AP_Preferences
from .properties import AUTOSAVE_PG_ProjectSettings, AUTOSAVE_PT_ProjectPanel

# Module-level singleton - persists for the lifetime of the addon
_manager = AutoSaveManager()


def register():
    """Register classes, Scene property, translations, and the timer."""
    # 1. Register classes
    bpy.utils.register_class(AUTOSAVE_AP_Preferences)
    bpy.utils.register_class(AUTOSAVE_PG_ProjectSettings)
    bpy.utils.register_class(AUTOSAVE_PT_ProjectPanel)

    # 2. Attach per-project settings to scene
    bpy.types.Scene.autosave_project_settings = bpy.props.PointerProperty(
        type=AUTOSAVE_PG_ProjectSettings,
    )

    # 3. Register Translations (English is the source language)
    bpy.app.translations.register(__name__, i18n.translations_dict)

    # 4. Start the timer
    _manager.register()


def unregister():
    """Reverse of register(). Order matters: Stop the timer before touching classes or translations it may references"""
    _manager.unregister()

    bpy.app.translations.unregister(__name__)
    del bpy.types.Scene.autosave_project_settings

    bpy.utils.unregister_class(AUTOSAVE_PT_ProjectPanel)
    bpy.utils.unregister_class(AUTOSAVE_PG_ProjectSettings)
    bpy.utils.unregister_class(AUTOSAVE_AP_Preferences)


if __name__ == "__main__":
    register()
