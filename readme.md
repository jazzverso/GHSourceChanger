<p align="center">
  <img src="images/logo.png" alt="Logo" width="500">
</p>

# 🎸 Guitar Hero Source Changer

**Organize your Guitar Hero Xbox 360 DLC & custom songs by game inside the launcher.**

[![Quick Start](https://img.shields.io/badge/JUMP%20TO-QUICK%20START-C2410C?style=for-the-badge)](#-usage)
[![License](https://img.shields.io/badge/VIEW-LICENSE-2E7D32?style=for-the-badge)](#-license--credit)
  <a href="[https://github.com/ElGuslml/GHWoR-Ultimate-Edition/r](https://github.com/jazzverso/GHSourceChanger/releases"><img alt="Downloads" src="[https://img.shields.io/github/downloads/ElGuslml/GHWoR-Ultimate-Edition/total](https://github.com/jazzverso/GHSourceChanger/)?style=for-the-badge&label=Downloads&color=30363d"></a>

A lightweight GUI or Python script that batch-updates the STFS **Title ID** (`0x360`) and **Title Name** (`0x1691`) on Xbox 360 `LIVE`, `PIRS`, and `CON ` packages so custom songs and setlists are neatly grouped inside the **[**Guitar Hero Warriors of Rock Ultimate Edition Launcher**](https://github.com/ElGuslml/GHWoR-Ultimate-Edition)**.

![Script CMD Window](images/script.png)

Instead of dumping hundreds of customs under **Guitar Hero: Warriors of Rock**, you can tag each folder or package with its actual source game (or a generic `Customs` group) and toggle entire setlists on or off in seconds.

## ✨ Before & After

### Before
Almost every custom track gets lumped into **Guitar Hero: Warriors of Rock** (570+ packages in testing), making it painful to tell which setlist is which.

![Before organizing DLC folder](images/before.png)

### After
Every game, prototype, and custom pack sits in its own clean, toggleable group.

![After organizing DLC folder — part 1](images/after.png)


## 🪄 Features

- **Zero external dependencies** — uses only the Python 3 standard library (`argparse`, `pathlib`, `shutil`, `struct`, `sys`).
- **Batch & recursive scanning** — point it at a single file or an entire folder tree.
- **Interactive mode** — just run the script with no arguments and follow the prompts.
- **20 built-in presets** — covers the Guitar Hero, Band Hero, and DJ Hero franchises plus a `custom` bucket.
- **Safe editing** — supports `--dry-run` previews and optional `.bak` backups before modifying files.
- **Automatic name matching** — passing a preset Title ID automatically fills in the matching Title Name unless you override it with `--source`.
- **Windows-friendly console output** — reconfigures stdout with `errors="replace"` to prevent `UnicodeEncodeError` crashes on `cp1252`.

## 📋Requirements

- Python **3.10+** (uses `int | None` union type syntax)

  > [!IMPORTANT]
> **💿 You need your own legally dumped files.** This tool was created in a clean room and does not include any game source code, copyrighted code, or game files — and never will.
>
> - All Xbox 360 packages, DLC, and song files must be legally dumped and supplied by you from copies you own.
> - This tool only edits metadata headers (Title ID and Title Name) on files you already have.
> - Please do not ask for game files, and do not share them or links to them.
> - *This project is not affiliated with or endorsed by Activision, Neversoft, or Microsoft.*

## 🚀 Usage

## 🖥️ Desktop GUI (Recommended)

No Python installation required — just download and run the **[**release**](https://github.com/jazzverso/GHSourceChanger/releases)**. `.exe`.


![Guitar Hero Source Changer GUI](images/gui.png)

### Features

- **No setup required** — standalone Windows executable with a clean dark-mode interface.
- **File & folder browser** — pick a single STFS package (`LIVE`, `PIRS`, or `CON `) or an entire folder with **Browse File** / **Browse Folder**.
- **Recursive scanning & automatic backups** — toggle **Scan subfolders recursively** and **Create .bak backups** right from the main window.
- **Built-in preset dropdown** — pick any of the 20 game presets (`gh1`, `gh2`, `gh80s`, `gh3`, `gha`, `ghwt`, `ghm`, `ghsh`, `gh5`, etc.) to auto-fill both **Title ID** and **Title Name**, or select `(keep / custom)` to enter your own values.
- **Color-coded Output Log** — instant visual feedback for every file:
  - `[INFO]` — current metadata from **Scan / List**
  - `[DRY]` (yellow) — preview of changes from **Dry Run**
  - `[DONE]` (green) — completed updates from **Apply Changes**
- **Clear Log** button to reset the output window between batches.

### How to Use

1. **Select your target** — click **Browse Folder** (or **Browse File**) to pick the folder or package you want to update. Check **Scan subfolders recursively** if your songs are inside nested folders, and leave **Create .bak backups** checked if you want backup copies saved first.

   <img src="images/gui-select-folder.png" alt="Select a target folder" width="800">

2. **Choose a Preset (or enter custom values)** — open the **Preset** dropdown and select the source game (for example, `gh1`). This automatically fills in the matching **Title ID (hex or preset)** and **Title Name (max 64 chars)**, which you can still edit manually.

   <img src="images/gui-choose-preset.png" alt="Choose a game preset" width="800">

3. **Scan / List** *(optional)* — click **Scan / List** to inspect each package's current Title ID and Title Name without changing any files.

   <img src="images/gui-scanlist.png" alt="Scan and list current metadata" width="800">

4. **Dry Run** *(recommended)* — click **Dry Run** to preview the exact `old -> new` changes in yellow before writing to disk.

   <img src="images/gui-dryrun.png" alt="Preview changes with Dry Run" width="800">

5. **Apply Changes** — click **Apply Changes** to update all matching STFS packages. Green `[DONE]` lines confirm each file, followed by a summary count of updated, skipped, and errored files.

   <img src="images/gui-run.png" alt="Apply changes and view results" width="800">
   
   ## 🛠️ Build from Source (GUI `.exe`)

If you want to compile the Windows executable yourself instead of downloading the release `.exe`:

### Prerequisites

- **Python 3.10+**
- **PyInstaller** (`pip install pyinstaller`)
- The following files in the same source folder:
  - `gh_source_gui.py`
  - 'change_gh_source.py'
  - `app.ico`
  - `logo.png`

### Build Command (PowerShell)

Open PowerShell inside the source folder and run:

```powershell
pyinstaller --noconfirm --clean --onefile --windowed --name "GHSourceChanger" `
  --icon "app.ico" `
  --add-data "app.ico;." `
  --add-data "logo.png;." `
  gh_source_gui.py
  ```


When the build finishes, you'll find the standalone executable at:
dist\GHSourceChanger.exe

  ## 📜 Interactive Script (Intermediate)

Run the script with no arguments:

```bash
python change_gh_source.py
```

 
Run 'change_gh_source.py' You'll be prompted for:
<img src="images/step-1.png" alt="Step 1 CMD" width="800">
1. A file or folder path (you can just drag and drop the fild / folder onto the window and press enter)
<img src="images/step-2.png" alt="Step 2 CMD" width="800">
2. Whether to scan subfolders
<img src="images/step-3.png" alt="Step 3 CMD" width="800">
3. A Title ID preset, hex value, or blank to list current metadata
<img src="images/step-4.png" alt="Step 4 CMD" width="800">
4. An optional custom Title Name (leave blank to use the preset name)
<img src="images/step-5.png" alt="Step 5 CMD" width="800">
5. Whether to create `.bak` backups before modifying
<img src="images/step-6.png" alt="Step 6 CMD" width="800">
It runs on all files in the specified folder or converts the singular file you chose.
It should finish in seconds depending on the size of your folder.

  ## ⌨️ Command-Line Mode (Advanced - Not Recommended)

```bash
python change_gh_source.py [options] <path> [path ...]
```

#### 📄 Options

| Flag | Long Flag | Description |
| --- | --- | --- |
| `-t` | `--title-id` | New Title ID (preset key or 8-digit hex value like `0x41560819`). |
| `-s` | `--source` | New Title Name text (max 64 characters). Auto-matches the preset Title ID if omitted. |
| `-r` | `--recursive` | Scan subfolders recursively. |
| `-b` | `--backup` | Create a `.bak` backup before editing each file. |
| `-l` | `--list-only` | Display current Title IDs and names without making changes. |
| `-n` | `--dry-run` | Preview what would change without writing to disk. |

#### 📦 Examples

List current metadata for all STFS packages in a folder:

```bash
python change_gh_source.py -l "D:\....\GH DLC" (Use your own path)
```

Preview assigning a folder of customs to **Guitar Hero III: Legends of Rock**:

```bash
python change_gh_source.py -t gh3 -r -n "D:\....\GH3" (Use your own path)
```

Update a folder to **Guitar Hero World Tour** with `.bak` backups:

```bash
python change_gh_source.py -t ghwt -r -b "D:\....\GHWT" (Use your own path)
```

Assign a custom Title ID and display name:

```bash
python change_gh_source.py -t 0x4156FFFF -s "Warriors of Rock Customs" "D:\....\Customs" (Use your own path)
```

#### 🧩 Built-in Title ID Presets

Official retail Title IDs are used where applicable; custom group IDs use the `0x4156FFFx` range.

| Preset | Title ID | Title Name |
| --- | --- | --- |
| `gh1` | `0x4156FFFE` | Guitar Hero |
| `gh2` | `0x415607E7` | Guitar Hero II |
| `gh80s` | `0x4156FFFD` | Guitar Hero Encore Rock The 80s |
| `gh3` | `0x415607F7` | Guitar Hero III: Legends of Rock |
| `gha` | `0x41560819` | Guitar Hero Aerosmith |
| `ghwt` | `0x4156081A` | Guitar Hero World Tour |
| `ghm` | `0x4156FFF5` | Guitar Hero Metallica |
| `ghsh` | `0x4156FFF4` | Guitar Hero Smash Hits |
| `gh5` | `0x41560840` | Guitar Hero 5 |
| `ghvh` | `0x4156FFF6` | Guitar Hero Van Halen |
| `gh6p` | `0x4156FFFC` | Guitar Hero 6 Prototype |
| `ghwor` | `0x41560883` | Guitar Hero : Warriors of Rock |
| `ghot` | `0x4156FFFA` | Guitar Hero On Tour |
| `ghotd` | `0x4156FFF9` | Guitar Hero On Tour Decades |
| `ghotm` | `0x4156FFF8` | Guitar Hero On Tour Modern Hits |
| `bh` | `0x4156FFF7` | Band Hero |
| `bh2` | `0x4156FFFB` | Band Hero 2 |
| `djh1` | `0x4156FFF3` | DJ Hero |
| `djh2` | `0x4156FFF2` | DJ Hero 2 |
| `custom` | `0x4156FFFF` | Customs |

## ️️⚙️ How It Works

For every valid STFS package (`LIVE`, `PIRS`, or `CON ` header), the script updates:

- **Title ID** at offset `0x360` (4-byte big-endian unsigned integer)
- **Title Name** at offset `0x1691` (`0x80` / 128 bytes, null-padded UTF-16BE, up to 64 characters)

Files that don't match those headers or already have the `.bak` extension are skipped automatically.

## 🎓 License / Credit

Licensed under the [GPL-3.0 License](LICENSE).

Created by **Jazzverso**

## 🤖 About AI Usage

This script was built and bug-tested by **Jazzverso** with assistance from Gemini.

## ⚠️ Disclaimer
*This tool is not affiliated with or endorsed by Activision, Neversoft, or Microsoft.*
