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
        default=false
    )

    save_directory: bpy.props.StringProperty(
        name="Save directory (empty = next to .blend)",
        description="Target folder for autosaves. Leave empty for same folder as .blend",
        subtype='DIR_PATH',
        default="",
    )