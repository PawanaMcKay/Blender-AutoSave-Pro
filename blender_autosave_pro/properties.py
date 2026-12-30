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

        # Resolve the addon preferences robustly. The addon may be installed under different names
        # depending on how it was installed (manual, platform, etc).
        prefs = None
        addon_module = __package__.rsplit(".", 1)[0]  # 'blender_autosave_pro'
        addon = context.preferences.addons.get(addon_module)
        if addon is not None:
            prefs = addon.preferences


        # When global scope is active, show a hint instead of editable fields
        # This prevents confusion about which settings are actually in effect
        if prefs is not None and prefs.use_global_settings:
            layout.label(
                text="Using global settings (change in Addon Preferences)",
                icon="INFO",
            )
            return

        settings = context.scene.autosave_project_settings
        layout.prop(settings, "interval_minutes")
        layout.prop(settings, "save_to_new_file")
        layout.prop(settings, "save_directory")
