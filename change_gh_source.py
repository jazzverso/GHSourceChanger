#!/usr/bin/env python3
"""Batch-update STFS Title ID (0x360) and/or Title Name (0x1691) on Xbox 360 LIVE/PIRS/CON packages by Jazzverso"""

import argparse
import shutil
import struct
import sys
from pathlib import Path

STFS_MAGICS = (b"LIVE", b"PIRS", b"CON ")
TITLE_ID_OFFSET = 0x360
TITLE_NAME_OFFSET = 0x1691
TITLE_NAME_BYTE_LEN = 0x80  # 128 bytes (up to 64 UTF-16BE characters)

# Verified Xbox 360 Guitar Hero Title IDs + custom group IDs (0x4156FFFx)
KNOWN_TITLE_IDS = {
    "gh1": (0x4156FFFE, "Guitar Hero"),
    "gh2": (0x415607E7, "Guitar Hero II"),
    "gh80s": (0x4156FFFD, "Guitar Hero Encore Rock The 80s"),
    "gh3": (0x415607F7, "Guitar Hero III: Legends of Rock"),
    "gha": (0x41560819, "Guitar Hero Aerosmith"),
    "ghwt": (0x4156081A, "Guitar Hero World Tour"),
    "ghm": (0x4156FFF5, "Guitar Hero Metallica"),
    "ghsh": (0x4156FFF4, "Guitar Hero Smash Hits"),
    "gh5": (0x41560840, "Guitar Hero 5"),
    "ghvh": (0x4156FFF6, "Guitar Hero Van Halen"),
    "gh6p": (0x4156FFFC, "Guitar Hero 6 Prototype"),
    "ghwor": (0x41560883, "Guitar Hero : Warriors of Rock"),
    "ghot": (0x4156FFFA, "Guitar Hero On Tour"),
    "ghotd": (0x4156FFF9, "Guitar Hero On Tour Decades"),
    "ghotm": (0x4156FFF8, "Guitar Hero On Tour Modern Hits"),
    "bh": (0x4156FFF7, "Band Hero"),
    "bh2": (0x4156FFFB, "Band Hero 2"),
    "djh1": (0x4156FFF3, "DJ Hero"),
    "djh2": (0x4156FFF2, "DJ Hero 2"),
    "custom": (0x4156FFFF, "Customs"),
}
TITLE_ID_TO_NAME = {tid: label for tid, label in KNOWN_TITLE_IDS.values()}

# Prevent UnicodeEncodeError crashes on Windows consoles (cp1252)
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(errors="replace")
    except Exception:
        pass


def is_stfs_file(path: Path) -> bool:
    try:
        if not path.is_file() or path.stat().st_size < TITLE_NAME_OFFSET + TITLE_NAME_BYTE_LEN:
            return False
        with path.open("rb") as f:
            magic = f.read(4)
        return magic in STFS_MAGICS
    except OSError:
        return False


def parse_title_id(value: str) -> int:
    key = value.strip().lower()
    if key in KNOWN_TITLE_IDS:
        return KNOWN_TITLE_IDS[key][0]
    cleaned = key.removeprefix("0x")
    if len(cleaned) == 0 or len(cleaned) > 8:
        raise ValueError(
            f"Invalid Title ID {value!r}. Use a preset ({', '.join(KNOWN_TITLE_IDS)}) or an 8-digit hex value like 0x41560819."
        )
    return int(cleaned, 16)


def read_metadata(path: Path) -> tuple[int, str]:
    with path.open("rb") as f:
        f.seek(TITLE_ID_OFFSET)
        title_id = struct.unpack(">I", f.read(4))[0]
        f.seek(TITLE_NAME_OFFSET)
        raw_name = f.read(TITLE_NAME_BYTE_LEN)
    title_name = raw_name.decode("utf-16-be", errors="ignore").rstrip("\x00")
    return title_id, title_name


def write_metadata(
    path: Path,
    new_title_id: int | None = None,
    new_title_name: str | None = None,
    backup: bool = False,
) -> None:
    if new_title_name is not None:
        encoded = new_title_name.encode("utf-16-be")
        if len(encoded) > TITLE_NAME_BYTE_LEN:
            raise ValueError(
                f"Source name is too long ({len(new_title_name)} chars). Maximum is {TITLE_NAME_BYTE_LEN // 2} characters."
            )
        padded_name = encoded + b"\x00" * (TITLE_NAME_BYTE_LEN - len(encoded))
    else:
        padded_name = None

    if backup:
        bak_path = path.with_name(path.name + ".bak")
        if not bak_path.exists():
            shutil.copy2(path, bak_path)

    with path.open("r+b") as f:
        if new_title_id is not None:
            f.seek(TITLE_ID_OFFSET)
            f.write(struct.pack(">I", new_title_id))
        if padded_name is not None:
            f.seek(TITLE_NAME_OFFSET)
            f.write(padded_name)


def collect_targets(paths: list[str], recursive: bool) -> list[Path]:
    targets: list[Path] = []
    for raw in paths:
        p = Path(raw.strip().strip('"').strip("'")).expanduser()
        try:
            if p.is_file():
                targets.append(p)
            elif p.is_dir():
                iterator = p.rglob("*") if recursive else p.iterdir()
                for item in sorted(iterator):
                    try:
                        if item.is_file() and not item.name.endswith(".bak"):
                            targets.append(item)
                    except OSError:
                        print(f"[SKIP] Cannot access: {item}")
            else:
                print(f"[SKIP] Path not found: {p}")
        except OSError as exc:
            print(f"[SKIP] Cannot scan {p}: {exc}")
    return targets


def interactive_mode() -> argparse.Namespace:
    print("=== Xbox 360 Guitar Hero Source & Title ID Batch Updater ===")
    target = input("Enter file or folder path: ").strip()
    if not target:
        print("No path entered. Exiting.")
        sys.exit(0)

    recursive_ans = input("Scan subfolders too? (y/N): ").strip().lower()
    recursive = recursive_ans in ("y", "yes")

    print("\nKnown Title ID presets:")
    for key, (tid, label) in KNOWN_TITLE_IDS.items():
        print(f"  {key:<6} -> 0x{tid:08X} ({label})")
    tid_input = input("New Title ID (preset, hex like 0x41560819, or leave blank to keep/list): ").strip()

    default_name = None
    if tid_input:
        try:
            parsed_tid = parse_title_id(tid_input)
            default_name = TITLE_ID_TO_NAME.get(parsed_tid)
        except ValueError:
            pass

    if default_name:
        new_source = input(f"New Title Name text (leave blank for '{default_name}'): ").strip()
        if not new_source:
            new_source = default_name
    else:
        new_source = input("New Title Name text (leave blank to keep unchanged): ").strip()

    list_only = not tid_input and not new_source
    backup = False
    if not list_only:
        backup_ans = input("Create .bak backups before modifying? (Y/n): ").strip().lower()
        backup = backup_ans not in ("n", "no")

    return argparse.Namespace(
        paths=[target],
        title_id=tid_input if tid_input else None,
        source=new_source if new_source else None,
        recursive=recursive,
        backup=backup,
        list_only=list_only,
        dry_run=False,
    )


def main() -> None:
    is_interactive = len(sys.argv) == 1
    try:
        if is_interactive:
            args = interactive_mode()
        else:
            parser = argparse.ArgumentParser(
                description="Batch-update STFS Title ID (0x360) and/or Title Name (0x1691) in Xbox 360 packages."
            )
            parser.add_argument("paths", nargs="+", help="One or more files or folders to process.")
            parser.add_argument(
                "-t",
                "--title-id",
                help=f"New Title ID (preset: {', '.join(KNOWN_TITLE_IDS)}; or hex like 0x41560819).",
            )
            parser.add_argument(
                "-s",
                "--source",
                help="New Title Name text (auto-matches the preset Title ID if omitted).",
            )
            parser.add_argument("-r", "--recursive", action="store_true", help="Scan subfolders recursively.")
            parser.add_argument("-b", "--backup", action="store_true", help="Create .bak backup before editing.")
            parser.add_argument("-l", "--list-only", action="store_true", help="Only display current Title IDs and names.")
            parser.add_argument("-n", "--dry-run", action="store_true", help="Preview changes without writing.")
            args = parser.parse_args()

        if not args.list_only and not args.title_id and not args.source:
            print("Error: Provide --title-id, --source, or --list-only.")
            return

        new_title_id = parse_title_id(args.title_id) if args.title_id else None

        # Auto-match Title Name to the Title ID when --source is left blank
        new_source = args.source
        if new_title_id is not None and not new_source:
            new_source = TITLE_ID_TO_NAME.get(new_title_id)

        if new_source:
            byte_len = len(new_source.encode("utf-16-be"))
            if byte_len > TITLE_NAME_BYTE_LEN:
                print(f"Error: '{new_source}' is too long ({len(new_source)} chars; max {TITLE_NAME_BYTE_LEN // 2}).")
                return

        targets = collect_targets(args.paths, args.recursive)
        updated = 0
        skipped = 0
        errors = 0

        for path in targets:
            if not is_stfs_file(path):
                skipped += 1
                continue

            try:
                old_id, old_name = read_metadata(path)
                if args.list_only:
                    print(f"[INFO] {path.name}: ID=0x{old_id:08X} | Name={old_name!r}")
                    continue

                id_changed = new_title_id is not None and old_id != new_title_id
                name_changed = new_source is not None and old_name != new_source
                if not id_changed and not name_changed:
                    print(f"[OK]   {path.name}: already ID=0x{old_id:08X} | Name={old_name!r}")
                    continue

                target_id = new_title_id if new_title_id is not None else old_id
                target_name = new_source if new_source is not None else old_name

                if args.dry_run:
                    print(
                        f"[DRY]  {path.name}: ID 0x{old_id:08X}->0x{target_id:08X} | "
                        f"Name {old_name!r}->{target_name!r}"
                    )
                    updated += 1
                    continue

                write_metadata(
                    path,
                    new_title_id=new_title_id if id_changed else None,
                    new_title_name=new_source if name_changed else None,
                    backup=args.backup,
                )
                print(
                    f"[DONE] {path.name}: ID 0x{old_id:08X}->0x{target_id:08X} | "
                    f"Name {old_name!r}->{target_name!r}"
                )
                updated += 1
            except Exception as exc:
                errors += 1
                print(f"[ERR]  {path.name}: {exc}")

        print()
        if args.list_only:
            print(f"Scanned {len(targets)} file(s) ({skipped} non-STFS skipped, {errors} error(s)).")
        else:
            mode = "Would update" if args.dry_run else "Updated"
            print(f"{mode} {updated} file(s) ({skipped} non-STFS skipped, {errors} error(s)).")
    except Exception as exc:
        print(f"\n[FATAL] {exc}")
    finally:
        if is_interactive:
            input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()