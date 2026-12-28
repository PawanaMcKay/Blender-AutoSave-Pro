# Sanity tests for the PropertyGroup definitions. These check that class attributes exist with expected names -
# they catch accidental renames during refactoring

from blender_autosave_pro.properties import AUTOSAVE_PG_ProjectSettings
from blender_autosave_pro.preferences import AUTOSAVE_AP_Preferences

def test_project_settings_defines_expected_fields():
    for field in ("interval_minutes", "save_to_new_file", "save_directory"):
        assert field in AUTOSAVE_PG_ProjectSettings.__annotations__, (
            f"Missing field: {field}"
        )

def test_preferences_defines_expected_fields():
    expected = {
        "use_global_settings",
        "interval_minutes",
        "save_to_new_file",
        "save_directory",
    }
    annotations = set(AUTOSAVE_AP_Preferences.__annotations__)
    assert expected.issubset(annotations), (
        f"Missing fields: {expected - annotations}"
    )