# i18n.py
# Translation catalog for AutoSave Pro.
# English source strings are the msgids and need no entries here.
# Each locale maps (context, msgid) -> translated string.

translations_dict = {
    "de_DE": {
        ("*", "Save Interval (minutes)"): "Speicherintervall (Minuten)",
        ("*", "Save to new file"): "In neue Datei speichern",
        ("*", "Save directory (empty = next to .blend)"): "Zielordner (leer = neben .blend)",
        ("*", "Scope"): "Geltungsbereich",
        ("*", "Use global settings"): "Globale Einstellungen verwenden",
        ("*", "AutoSave Settings"): "AutoSave-Einstellungen",
        (
            "*",
            "Per-project settings are configured in Scene Properties",
        ): "Pro-Projekt-Einstellungen werden in den Szenen-Eigenschaften konfiguriert",
    },
    "fr_FR": {
        ("*", "Save Interval (minutes)"): "Intervalle de sauvegarde (minutes)",
        ("*", "Save to new file"): "Enregistrer dans un nouveau fichier",
        (
            "*",
            "Save directory (empty = next to .blend)",
        ): "Dossier de sauvegarde (vide = à côté du .blend)",
        ("*", "Scope"): "Portée",
        ("*", "Use global settings"): "Utiliser les paramètres globaux",
        ("*", "AutoSave Settings"): "Paramètres AutoSave",
        (
            "*",
            "Per-project settings are configured in Scene Properties",
        ): "Les paramètres par projet se configurent dans les propriétés de scène",
    },
}
