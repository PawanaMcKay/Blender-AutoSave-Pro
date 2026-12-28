# Global addon preferences and scope selector.
# The scope flag determines whether global or per-project settings are used at runtime.
# Global settings remain editable at all times so users can switch back and forth without losing values.

import bpy


class AUTOSAVE_AP_Preferences(bpy.types.AddonPreferences):
    """Global AutoSave configuration + scope control."""

    bl_idname = __package__

    # Scope control
    use_global_settings: bpy.props.BoolProperty(
        name="Use global settings",
        description="Use global autosave settings instead of per-project settings",
        default=True,
    )

    # Global AutoSave Settings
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

    def draw(self, context):
        layout = self.layout

        # Scope Selector
        layout.label(text="Scope")
        layout.prop(self, "use_global_settings", toggle=True)

        layout.separator()

        # Global Settings box (greyed out when per-project mode is active)
        box = layout.box()
        box.label(text="AutoSave Settings")
        box.enabled = self.use_global_settings

        col = box.column()
        col.prop(self, "interval_minutes")
        col.prop(self, "save_to_new_file")
        col.prop(self, "save_directory")

        if not self.use_global_settings:
            layout.label(
                text="Per-project settings are configured in Scene Properties",
                icon="INFO",
            )
