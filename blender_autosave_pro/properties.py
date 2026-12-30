# Per Project AutoSave Settings, stored on the Scene datablock.
# Values persist inside the .blend file, allowing each project to override global behaviour (e.g. more frequent saves for client work)

import bpy


class AUTOSAVE_PG_ProjectSettings(bpy.types.PropertyGroup):
    """Per-project AutoSave configuration.

    Attached to bpy.types.Scene via a PointerProperty in __init__.py.
    Only takes effect when the user selects "Per Project" scope in the global preferences.
    """

    interval_minutes: bpy.props.IntProperty(
        name="Save Interval (minutes)",
        description="How often to automatically save",
        default=5,
        min=1,
        max=120,
    )

    save_to_new_file: bpy.props.BoolProperty(
        name="Save to new file",
        description="Create a new file with timestamp on each autosave",
        default=False,
    )

    save_directory: bpy.props.StringProperty(
        name="Save directory (empty = next to .blend)",
        description="Target folder for autosaves. Leave empty for same folder as .blend",
        subtype="DIR_PATH",
        default="",
    )


def _get_addon_preferences(context):
    """Return the adon preferences object, or None if unavailable"""
    addon_module = __package__.rsplit(".", 1)[0]
    addon = context.preferences.addons.get(addon_module)
    return addon.preferences if addon is not None else None


class AUTOSAVE_PT_ProjectPanel(bpy.types.Panel):
    """Panel in Scene Properties showing per-project autosave settings.

    Only draw when global scope is disabled - otherwise the settings
    would be ignored and showing them would be confusing
    """

    bl_label = "AutoSave Settings"
    bl_idname = "SCENE_PT_autosave_project"
    bl_space_type = "PROPERTIES"
    bl_region_type = "WINDOW"
    bl_context = "scene"

    def draw(self, context):
        layout = self.layout
        prefs = _get_addon_preferences(context)

        # Default to project scope only if explicitly set to False.
        # When prefs is None (addon not found), assume global scope is active
        # to avoid accidentally exposing project settings.
        use_global = prefs.use_global_settings if prefs is not None else True

        if use_global:
            layout.label(
                text="Using global settings (change in Addon Preferences)",
                icon="INFO",
            )
            return

        settings = context.scene.autosave_project_settings
        layout.prop(settings, "interval_minutes")
        layout.prop(settings, "save_to_new_file")
        layout.prop(settings, "save_directory")
