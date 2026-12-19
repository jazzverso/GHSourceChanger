&lt;div align=&quot;center&quot;&gt;

# 🎸 GH Source Changer

**Organize your Guitar Hero Xbox 360 DLC & custom songs by game inside the launcher.**

[License: GPL v3](https://www.google.com/search?q=LICENSE)
[](https://www.python.org/)
[](#features)
[](#requirements)

[Before & After](#-before--after) • [Quick Start](#-usage) • [Presets](#-built-in-title-id-presets) • [How It Works](#️-how-it-works) • [License](#-license--credit)

&lt;/div&gt;

---

A lightweight Python script that batch-updates the STFS **Title ID** (`0x360`) and **Title Name** (`0x1691`) on Xbox 360 `LIVE`, `PIRS`, and `CON ` packages so custom songs and setlists are neatly grouped inside the [**Guitar Hero: Warriors of Rock — Ultimate Edition Launcher**](https://github.com/ElGuslml/GHWoR-Ultimate-Edition).

Instead of dumping hundreds of customs under **Guitar Hero: Warriors of Rock**, you can tag each folder or package with its actual source game (or a generic `Customs` group) and toggle entire setlists on or off in seconds.



> [!TIP]
> **New to command-line tools?** Just double-click or run `python change_gh_source.py` with no arguments to launch **Interactive Mode**—you can drag and drop your folder straight onto the window.

## ✨ Before & After

Almost every custom track gets lumped into **Guitar Hero: Warriors of Rock** (570+ packages in testing), making it painful to tell which setlist is which. After running the script, every game, prototype, and custom pack sits in its own clean, toggleable group.

| Before | After |
| :---: | :---: |
|  | <br> |

## Features

- **Zero external dependencies** — uses only the Python 3 standard library (`argparse`, `pathlib`, `shutil`, `struct`, `sys`).
- **Batch & recursive scanning** — point it at a single file or an entire folder tree.
- **Interactive mode** — run the script with no arguments and follow the prompts.
- **20 built-in presets** — covers the Guitar Hero, Band Hero, and DJ Hero franchises plus a `custom` bucket.
- **Safe editing** — supports `--dry-run` previews and optional `.bak` backups before modifying files.
- **Automatic name matching** — passing a preset Title ID automatically fills in the matching Title Name unless you override it with `--source`.
- **Windows-friendly console output** — reconfigures stdout with `errors="replace"` to prevent `UnicodeEncodeError` crashes on `cp1252`.

## 📋 Requirements

- **Python 3.10+** (uses `int | None` union type syntax)
- No extra `pip` packages required

## 🚀 Usage

### Interactive Mode

Run the script with no arguments:

```bash
python change_gh_source.py
```

You'll be prompted for:

1. **A file or folder path** (you can drag and drop the folder onto the window and press Enter)
   
2. **Whether to scan subfolders**
   
3. **A Title ID preset, hex value, or blank** to list current metadata
   
4. **An optional custom Title Name** (leave blank to use the preset name)
   
5. **Whether to create `.bak` backups** before modifying
   

> [!IMPORTANT]
> Keep **`.bak` backups enabled** on your first run (or preview changes with `--dry-run`) until you're happy with how your packages show up in the launcher.

### Command-Line Mode

```bash
python change_gh_source.py [options] <path> [path ...]
```

#### Options

| Flag | Long Flag | Description |
| --- | --- | --- |
| `-t` | `--title-id` | New Title ID (preset key or 8-digit hex value like `0x41560819`). |
| `-s` | `--source` | New Title Name text (max 64 characters). Auto-matches the preset Title ID if omitted. |
| `-r` | `--recursive` | Scan subfolders recursively. |
| `-b` | `--backup` | Create a `.bak` backup before editing each file. |
| `-l` | `--list-only` | Display current Title IDs and names without making changes. |
| `-n` | `--dry-run` | Preview what would change without writing to disk. |

#### Examples

List current metadata for all STFS packages in a folder:

```bash
python change_gh_source.py -l "D:\...\GH DLC"
```

Preview assigning a folder of customs to **Guitar Hero III: Legends of Rock**:

```bash
python change_gh_source.py -t gh3 -r -n "D:\...\GH3"
```

Update a folder to **Guitar Hero World Tour** with `.bak` backups:

```bash
python change_gh_source.py -t ghwt -r -b "D:\...\GHWT"
```

Assign a custom Title ID and display name:

```bash
python change_gh_source.py -t 0x4156FFFF -s "Warriors of Rock Customs" "D:\...\Customs"
```

## 🎯 Built-in Title ID Presets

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

## ⚙️ How It Works

For every valid STFS package (`LIVE`, `PIRS`, or `CON ` header), the script updates:

- **Title ID** at offset `0x360` (4-byte big-endian unsigned integer)
- **Title Name** at offset `0x1691` (`0x80` / 128 bytes, null-padded UTF-16BE, up to 64 characters)

Files that don't match those headers or already have the `.bak` extension are skipped automatically.

## 🐞 Found a Problem?

Open an \[suspicious link removed\] and include:
- Which command or interactive step you ran
- The exact console output or error message

## 🤖 A Note About AI

This script was built and bug-tested by **Jazzverso** with assistance from Gemini.

## 📜 License & Credit

Licensed under the [GPL-3.0 License](https://www.google.com/search?q=LICENSE) — created by **Jazzverso**.

This tool is not affiliated with or endorsed by Activision, Neversoft, or Microsoft.