# Central autosave controller. All timer lifecycle and save logic lives here, isolated from registration and settings concerns

import os
import time

import bpy


class AutoSaveManager:
    """Owns the autosave timer and performs save operations.

    Responsibilities:
        - Register/unregister the Blender Timer
        - Resolve the active settings source (global vs. per-project)
        - Perform the actual save (in-place or as timestamped copy)

    Usage:
        manager = AutoSaveManager()
        manager.register()
        ...
        manager.unregister()
    """

    def __init__(self):
        self._last_save_time = 0.0
        self._timer_registered = False
        # Store a stable reference so is_registered() comparisons work
        self._timer_callback_ref = self._timer_callback

    # ===================
    # Settings resolution
    # ===================

    def _get_preferences(self):
        """Return global addon preferences, or None if the addon isn't registered (defensive against disabled state)"""
        from .preferences import AUTOSAVE_AP_Preferences

        for addon in bpy.context.preferences.addons.values():
            prefs = getattr(addon, "preferences", None)
            if isinstance(prefs, AUTOSAVE_AP_Preferences):
                return prefs
        return None

    def _get_active_settings(self):
        """Return the settings object to use for the next save.

        Resolves the global/per-project scope. Falls back to global settings if no scene is available (rare edge case)
        """
        prefs = self._get_preferences()
        if prefs is None:
            return None

        if prefs.use_global_settings:
            return prefs

        scene = bpy.context.scene
        if scene is None:
            return prefs  # defensive fallback

        return scene.autosave_project_settings

    # ===============
    # Timer Lifecycle
    # ===============

    def register(self):
        """Register the persistent autosave timer"""
        if not bpy.app.timers.is_registered(self._timer_callback_ref):
            bpy.app.timers.register(
                self._timer_callback_ref,
                first_interval=1.0,
                persistent=True,  # Survives File > Open
            )
            self._timer_registered = True
            print("[AutoSave Pro] Timer registered.")

    def unregister(self):
        """Unregister the autosave timer."""
        if bpy.app.timers.is_registered(self._timer_callback_ref):
            bpy.app.timers.unregister(self._timer_callback_ref)
            self._timer_registered = False
            print("[AutoSave Pro] Timer unregistered.")

    # ==============
    # Timer callback
    # ==============

    def _timer_callback(self):
        """Called once per second by Blender's event loop

        Returns 1.0 to keep the timer scheduled. Any Exception is
        caught here because an unhandled exception would cause
        Blender to deregister the timer permantently.
        """
        try:
            self._maybe_save()
        except Exception as exc:
            print(f"[AutoSave Pro] Timer callback error: {exc}")
        return 1.0

    def _maybe_save(self):
        """Trigger a save if the configured interval has elapsed

        Wrapped in try/except because this is called from a timer callback.
        If an exception propagates, Blender removes the timer and autosave
        stops working for the rest of the session
        """
        if not bpy.data.filepath:
            return  # No file open yet

        try:
            settings = self._get_active_settings()
        except Exception as exc:
            print(f"[AutoSave Pro] Settings lookup failed: {exc}")
            return

        if settings is None:
            return

        now = time.time()
        if now - self._last_save_time < settings.interval_minutes * 60:
            return

        self._last_save_time = now

        if settings.save_to_new_file:
            self._save_as_new_file(settings)
        else:
            self._save_over_current()

    # ===============
    # Save operations
    # ===============

    def _save_over_current(self):
        """Overwrite the current .blend file in place."""
        try:
            bpy.ops.wm.save_mainfile()
            print(f"[AutoSave Pro] Saved: {bpy.data.filepath}")
        except Exception as exc:
            print(f"[AutoSave Pro] Save failed: {exc}")

    def _save_as_new_file(self, settings):
        """Write a timestamped copy, leaving the active file unchanged.

        'copy=True' is essential here: it writes a snapshot without switching the user's current file path.
        """
        base_path = bpy.data.filepath
        if not base_path:
            return

        directory = (
            settings.save_directory if settings.save_directory else os.path.dirname(base_path)
        )
        base_name = os.path.splitext(os.path.basename(base_path))[0]
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        new_path = os.path.join(directory, f"{base_name}_autosave_{timestamp}.blend")

        try:
            bpy.ops.wm.save_as_mainfile(filepath=new_path, copy=True)
            print(f"[AutoSave Pro] Saved copy: {new_path}")
        except Exception as exc:
            print(f"[AutoSave Pro] Save-as failed: {exc}")
