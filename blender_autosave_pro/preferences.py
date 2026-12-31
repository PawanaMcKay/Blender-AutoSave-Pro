# Global addon preferences and scope selector.
# The scope flag determines whether global or per-project settings are used at runtime.
# Global settings remain editable at all times so users can switch back and forth without losing values.

import bpy

from . import updater


def _on_scope_changed(self, context):
    """Mark all scene panels as dirty so they redraw immediately
    when the global/project scope toggle changes"""
    wm = context.window_manager
    if wm is None:
        return
    for window in wm.windows:
        for area in window.screen.areas:
            if area.type == "PROPERTIES":
                area.tag_redraw()


class AUTOSAVE_AP_Preferences(bpy.types.AddonPreferences):
    """Global AutoSave configuration + scope control."""

    bl_idname = __package__

    # Scope control
    use_global_settings: bpy.props.BoolProperty(
        name="Use global settings",
        description="Use global autosave settings instead of per-project settings",
        default=True,
        update=_on_scope_changed,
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

    # Internal Attributes (no bpy.props, just python)
    _update_available: tuple | None = None
    _update_check_started: bool = False

    # ==================
    # Update Check Logic
    # ==================

    def _on_update_result(self, result):
        """Will be executed from background thread
        Calculates a background callback, that updates the UI"""
        if result is None:
            return
        self._schedule_ui_update(result)

    def _schedule_ui_update(self, result):
        """Executes the UI-Update in the Main Thread.
        bpy.app.timers-Callbacks run exactly in the main thread"""

        def _apply():
            self._update_available = result
            # Preferences Editor forced to redraw
            wm = bpy.context.window_manager
            if wm:
                for window in wm.windows:
                    for area in window.screen.areas:
                        if area.type == "PREFERENCES":
                            area.tag_redraw()
            return None  # Log out timer

        bpy.app.timers.register(_apply, first_interval=0.1)

    def _maybe_start_update_check(self):
        """Starts the Update Check exactly one time per session"""
        if self._update_check_started:
            return
        self._update_check_started = True

        from . import updater

        if updater._platform_managed():
            return  # Platform handles updates

        from . import __version__, _version_tuple

        current = _version_tuple(__version__)
        updater.check_in_background(current, self._on_update_result)

    def draw(self, context):
        layout = self.layout

        from . import updater

        if not updater._platform_managed():
            self._maybe_start_update_check()
            if self._update_available:
                self._draw_update_banner(layout)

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

        # --- Update Hint ---
        from . import __version__, _version_tuple

        current = _version_tuple(__version__)

        def _on_result(result):
            # Will be called from a background-thread - UI-Updates need to run in the background thread.
            # For simplicity we save the result and draw() reads it at next redraw
            self._update_available = result

        if not hasattr(self, "_update_available"):
            self._update_available = None
            updater.check_in_background(current, _on_result)

        if self._update_available:
            tag, _ = self._update_available
            box = layout.box()
            box.label(text=f"Update available: {tag}", icon="INFO")
            box.label(text="Download from GitHub Releases")

    def _draw_update_banner(self, layout):
        tag, _ = self._update_available
        box = layout.box()
        box.alert = True  # red border for attention
        box.label(text=f"Update available: {tag}", icon="INFO")

        row = box.row()
        row.operator(
            "wm.url_open",
            text=f"Open release {tag} on GitHub",
            icon="URL",
        ).url = f"https://github.com/{updater.GITHUB_REPO}/releases/tag/{tag}"
