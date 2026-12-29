# AutoSave Pro

A Blender addon that automatically saves your work at configurable intervals – with the flexibility to choose between **global** settings (applied across all projects) and **per-project** settings (stored inside each `.blend` file).

Ideal for users who want different save behaviour for client work (more frequent, timestamped backups) versus personal projects.

![Blender](https://img.shields.io/badge/Blender-4.0%2B-orange)
![License](https://img.shields.io/badge/license-MIT-blue)

---

## Features

- **Configurable save interval** – set how often autosave runs (1–120 minutes)
- **Two save modes**
  - *Overwrite current file* – classic autosave behaviour
  - *Save to new file* – creates a timestamped copy (`project_autosave_YYYYMMDD_HHMMSS.blend`) without switching the active file
- **Global vs. per-project scope** – use one configuration everywhere, or override it per `.blend` file
- **Custom save directory** – keep autosaves out of your main project folder
- **Translations** – English (default), German, French, Simplified Chinese
- **No dependencies** – pure `bpy` / Python, no external packages required

---

## Installation

### From a Release (recommended)

1. Go to the [Releases](https://github.com/PawanaMcKay/Blender-AutoSave-Pro/releases) page of this repository.
2. Download the latest `blender_autosave_pro.zip`.
3. In Blender, open **Edit → Preferences → Add-ons**.
4. Click the **⌄** (dropdown) in the top-right corner and choose **Install from Disk…**.
5. Select the downloaded `.zip` file.
6. Enable the checkbox next to **AutoSave Pro**.
7. Click **Save Preferences** (or **Save as Default**) so the addon loads on next startup.

> **Note:** In Blender 4.2+ the addon installation UI is under **Preferences → Add-ons → Install from Disk**. On older versions the path is **Preferences → Add-ons → Install…**.

### From Source (for development)

```bash
git clone https://github.com/PawanaMcKay/Blender-AutoSave-Pro.git
```

Then either:

- **Option A – Symlink the folder** into Blender's addon directory:
  - Linux: `~/.config/blender/<version>/scripts/addons/`
  - macOS: `~/Library/Application Support/Blender/<version>/scripts/addons/`
  - Windows: `%APPDATA%\Blender Foundation\Blender\<version>\scripts\addons\`
  
  Symlink `blender_autosave_pro/` into that folder, restart Blender, and enable the addon in Preferences.

- **Option B – Zip it manually** and install via *Install from Disk*:
  ```bash
  zip -r blender_autosave_pro.zip blender_autosave_pro/
  ```

---

## Usage

### Global settings

Open **Edit → Preferences → Add-ons → AutoSave Pro** and click the **Preferences** button (or the addon's entry in the list).

| Setting | Description |
|---|---|
| **Use global settings** | Toggle between global and per-project configuration. When enabled, the settings below apply to *all* `.blend` files. |
| **Save Interval (minutes)** | How often the autosave fires. Range: 1–120 minutes. |
| **Save to new file** | If enabled, each autosave writes a new timestamped file instead of overwriting the current one. |
| **Save directory** | Target folder for autosaves. Leave empty to save next to the current `.blend`. |

> **Tip:** The global settings box stays editable at all times, so you can switch between global and per-project mode without losing your values.

### Per-project settings

When **Use global settings** is disabled, the addon reads its configuration from the current `.blend` file instead. You'll find the relevant panel in:

**Properties Editor → Scene tab → AutoSave Settings**

| Setting | Description |
|---|---|
| **Save Interval (minutes)** | Project-specific interval. |
| **Save to new file** | Project-specific copy behaviour. |
| **Save directory** | Project-specific target folder. |

These values are stored **inside the `.blend` file**, so they travel with the project. Different `.blend` files can have different settings – useful for treating client work differently from personal projects.

> **Note:** While **Use global settings** is enabled in Preferences, the Scene panel shows a hint instead of the editable fields. This is intentional – it prevents confusion about which settings are actually in effect.

### Common scenarios

**Frequent backups for client work**
1. Open the client project.
2. Preferences → AutoSave Pro → **uncheck** "Use global settings".
3. Scene tab → AutoSave Settings → set interval to 2 minutes, enable "Save to new file".
4. Choose a dedicated backup directory.
5. Save the `.blend` – the settings are stored with it.

**Simple in-place autosave for personal work**
1. Preferences → AutoSave Pro → **check** "Use global settings".
2. Set interval to 10 minutes.
3. Leave "Save to new file" disabled.

---

## How It Works

- The addon registers a **persistent timer** (`bpy.app.timers`) that ticks once per second.
- On each tick, it checks whether the configured interval has elapsed since the last save.
- If yes, it saves – either in place (`bpy.ops.wm.save_mainfile`) or as a timestamped copy (`bpy.ops.wm.save_as_mainfile(copy=True)`).
- The timer survives **File → Open**, so it keeps running when you switch projects.

**Limitations:**

- The timer only runs in the **Blender GUI**. In headless mode (`blender --background`) no timer is active, so autosave does not fire.
- If the file has never been saved (no `.blend` path yet), the addon skips the save – there's nowhere to write to.
- Autosave does not create recovery files after a crash – use Blender's built-in *Auto Save Temporary Files* for that.

---

## Development

### Requirements

- Python 3.10+
- Blender 4.0+
- Dev tools are managed centrally in `pyproject.toml`

### Setup

```bash
pip install --group dev .
```

### Running tests

```bash
# Fast mock-based tests (runs in CI on every push)
coverage run --source=blender_autosave_pro -m pytest tests/
coverage report -m

# Headless Blender tests (runs only on release tags)
blender --background --python-exit-code 1 --python tests/blender/test_addon.py
```

### Linting

```bash
ruff check .
ruff format --check .
```

### Release process

Push a tag matching `v*` (e.g. `v1.0.0`). The release workflow will:

1. Run the headless Blender tests
2. Create `blender_autosave_pro.zip`
3. Publish a GitHub Release with the zip attached

---

## Contributing

Contributions are welcome. Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Make sure tests and linters pass locally
4. Open a pull request

For larger changes, please open an issue first to discuss the approach.

---

## License

[MIT](LICENSE)