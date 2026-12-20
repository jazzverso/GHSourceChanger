#!/usr/bin/env python3
"""GUI wrapper for change_gh_source.py."""

from __future__ import annotations

import sys
import threading
import tkinter as tk
import traceback
from pathlib import Path
from tkinter import filedialog, font as tkfont, messagebox, ttk

try:
    from PIL import Image, ImageTk
except ImportError:  # pragma: no cover
    Image = None
    ImageTk = None

import change_gh_source as gh

# Dark palette (fallbacks if ui/color.h isn't parsed)
THEME = {
    "bg": "#0E1117",
    "panel": "#161B24",
    "panel_alt": "#1D2430",
    "border": "#2B3548",
    "text": "#E8EEF7",
    "muted": "#9AA7BC",
    "accent": "#4DA3FF",
    "accent_hover": "#6BB5FF",
    "ok": "#4ADE80",
    "warn": "#FACC15",
    "err": "#F87171",
}


def resource_path(relative: str) -> Path:
    """Resolve paths for both normal execution and PyInstaller bundles."""
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / relative


class GHSourceGUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Guitar Hero Source Changer v1.0")
        self.geometry("940x760")
        self.minsize(780, 660)
        self.configure(bg=THEME["bg"])

        icon_path = resource_path("app.ico")
        if icon_path.is_file():
            try:
                self.iconbitmap(default=str(icon_path))
            except Exception:
                pass

        self._worker: threading.Thread | None = None
        self._logo_photo: tk.PhotoImage | None = None
        self._ui_font, self._mono_font = self._load_fonts()
        self._configure_styles()
        self._build_ui()

    def _load_fonts(self) -> tuple[tuple[str, int], tuple[str, int]]:
        available = {f.lower() for f in tkfont.families(self)}

        if "segoe ui" in available:
            ui_family = "Segoe UI"
        else:
            try:
                ui_family = tkfont.nametofont("TkDefaultFont").actual("family") or "TkDefaultFont"
            except Exception:
                ui_family = "TkDefaultFont"

        if "consolas" in available:
            mono_family = "Consolas"
        else:
            try:
                mono_family = tkfont.nametofont("TkFixedFont").actual("family") or "TkFixedFont"
            except Exception:
                mono_family = "TkFixedFont"

        return (ui_family, 10), (mono_family, 9)

    def _load_logo(self, max_height: int = 170, max_width: int = 400) -> tk.PhotoImage | None:
        for name in ("logo.png", "logo.jpg", "logo.jpeg"):
            logo_path = resource_path(name)
            if not logo_path.is_file():
                continue

            if Image is not None and ImageTk is not None:
                try:
                    with Image.open(logo_path) as img:
                        img = img.convert("RGBA")
                        ratio = min(max_width / img.width, max_height / img.height)
                        size = (max(1, int(img.width * ratio)), max(1, int(img.height * ratio)))
                        resized = img.resize(size, Image.Resampling.LANCZOS)
                        return ImageTk.PhotoImage(resized)
                except Exception:
                    return None

            # Fallback for PNGs without Pillow (integer subsample only)
            if logo_path.suffix.lower() == ".png":
                try:
                    photo = tk.PhotoImage(file=str(logo_path))
                    scale = max(1, round(max(photo.width() / max_width, photo.height() / max_height)))
                    return photo.subsample(scale, scale) if scale > 1 else photo
                except Exception:
                    return None
        return None

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        try:
            if "clam" in style.theme_names():
                style.theme_use("clam")
        except Exception:
            pass

        style.configure("Panel.TFrame", background=THEME["panel"])
        style.configure("Root.TFrame", background=THEME["bg"])
        style.configure(
            "Title.TLabel",
            background=THEME["bg"],
            foreground=THEME["text"],
            font=(self._ui_font[0], 16, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=THEME["bg"],
            foreground=THEME["muted"],
            font=(self._ui_font[0], 9),
        )
        style.configure(
            "Header.TLabel",
            background=THEME["panel"],
            foreground=THEME["text"],
            font=(self._ui_font[0], 10, "bold"),
        )
        style.configure(
            "Field.TLabel",
            background=THEME["panel"],
            foreground=THEME["muted"],
            font=(self._ui_font[0], 9),
        )
        style.configure(
            "Accent.TButton",
            background=THEME["accent"],
            foreground="#08101C",
            borderwidth=0,
            padding=(14, 7),
            font=(self._ui_font[0], 9, "bold"),
        )
        style.map(
            "Accent.TButton",
            background=[("active", THEME["accent_hover"]), ("disabled", THEME["border"])],
        )
        style.configure(
            "Ghost.TButton",
            background=THEME["panel_alt"],
            foreground=THEME["text"],
            bordercolor=THEME["border"],
            padding=(10, 6),
            font=(self._ui_font[0], 9),
        )
        style.map("Ghost.TButton", background=[("active", THEME["border"])])
        style.configure(
            "Dark.TCheckbutton",
            background=THEME["panel"],
            foreground=THEME["text"],
            font=(self._ui_font[0], 9),
        )
        style.map("Dark.TCheckbutton", background=[("active", THEME["panel"])])

    def _build_ui(self) -> None:
        # Reserve the footer at the bottom first so log_card never crowds it out.
        footer = tk.Frame(self, bg=THEME["bg"])
        footer.pack(side="bottom", fill="x", padx=16, pady=(4, 10))
        tk.Label(
            footer,
            text="By Jazzverso © 2026",
            bg=THEME["bg"],
            fg=THEME["muted"],
            font=(self._ui_font[0], 9),
        ).pack(side="right")

        root = ttk.Frame(self, style="Root.TFrame", padding=(16, 16, 16, 6))
        root.pack(side="top", fill="both", expand=True)

        # Header + right-aligned scaled logo
        header = ttk.Frame(root, style="Root.TFrame")
        header.pack(fill="x", pady=(0, 12))

        header_text = ttk.Frame(header, style="Root.TFrame")
        header_text.pack(side="left", fill="x", expand=True)
        ttk.Label(header_text, text="Guitar Hero STFS Source & Title ID Updater", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header_text,
            text="Batch-update Xbox 360 LIVE/PIRS/CON Title ID (0x360) and Title Name (0x1691)",
            style="Subtitle.TLabel",
        ).pack(anchor="w")

        self._logo_photo = self._load_logo(max_height=170, max_width=400)
        if self._logo_photo is not None:
            logo_label = tk.Label(
                header,
                image=self._logo_photo,
                bg=THEME["bg"],
                bd=0,
                highlightthickness=0,
            )
            logo_label.pack(side="right", padx=(12, 0))

        # Target picker card
        target_card = ttk.Frame(root, style="Panel.TFrame", padding=12)
        target_card.pack(fill="x", pady=(0, 10))

        ttk.Label(target_card, text="Target File or Folder", style="Header.TLabel").grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 6)
        )
        self.path_var = tk.StringVar()
        path_entry = tk.Entry(
            target_card,
            textvariable=self.path_var,
            bg=THEME["panel_alt"],
            fg=THEME["text"],
            insertbackground=THEME["text"],
            relief="flat",
            font=self._mono_font,
        )
        path_entry.grid(row=1, column=0, columnspan=2, sticky="ew", ipady=5, padx=(0, 8))
        target_card.columnconfigure(0, weight=1)

        ttk.Button(target_card, text="Browse Folder", style="Ghost.TButton", command=self._pick_folder).grid(
            row=1, column=2, padx=(0, 6)
        )
        ttk.Button(target_card, text="Browse File", style="Ghost.TButton", command=self._pick_file).grid(
            row=1, column=3
        )

        self.recursive_var = tk.BooleanVar(value=True)
        self.backup_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            target_card, text="Scan subfolders recursively", variable=self.recursive_var, style="Dark.TCheckbutton"
        ).grid(row=2, column=0, sticky="w", pady=(8, 0))
        ttk.Checkbutton(
            target_card, text="Create .bak backups", variable=self.backup_var, style="Dark.TCheckbutton"
        ).grid(row=2, column=1, sticky="w", pady=(8, 0))

        # Metadata card
        meta_card = ttk.Frame(root, style="Panel.TFrame", padding=12)
        meta_card.pack(fill="x", pady=(0, 10))

        ttk.Label(meta_card, text="Metadata Override", style="Header.TLabel").grid(
            row=0, column=0, columnspan=4, sticky="w", pady=(0, 6)
        )

        ttk.Label(meta_card, text="Preset", style="Field.TLabel").grid(row=1, column=0, sticky="w")
        preset_keys = ["(keep / custom)"] + list(gh.KNOWN_TITLE_IDS.keys())
        self.preset_var = tk.StringVar(value=preset_keys[0])
        preset_combo = ttk.Combobox(meta_card, textvariable=self.preset_var, values=preset_keys, state="readonly", width=20)
        preset_combo.grid(row=2, column=0, sticky="ew", padx=(0, 10))
        preset_combo.bind("<<ComboboxSelected>>", self._on_preset_selected)

        ttk.Label(meta_card, text="Title ID (hex or preset)", style="Field.TLabel").grid(row=1, column=1, sticky="w")
        self.tid_var = tk.StringVar()
        tk.Entry(
            meta_card,
            textvariable=self.tid_var,
            bg=THEME["panel_alt"],
            fg=THEME["text"],
            insertbackground=THEME["text"],
            relief="flat",
            font=self._mono_font,
        ).grid(row=2, column=1, sticky="ew", ipady=4, padx=(0, 10))

        ttk.Label(meta_card, text="Title Name (max 64 chars)", style="Field.TLabel").grid(row=1, column=2, sticky="w")
        self.name_var = tk.StringVar()
        tk.Entry(
            meta_card,
            textvariable=self.name_var,
            bg=THEME["panel_alt"],
            fg=THEME["text"],
            insertbackground=THEME["text"],
            relief="flat",
            font=self._ui_font,
        ).grid(row=2, column=2, sticky="ew", ipady=4)

        meta_card.columnconfigure(1, weight=1)
        meta_card.columnconfigure(2, weight=2)

        # Action buttons
        actions = ttk.Frame(root, style="Root.TFrame")
        actions.pack(fill="x", pady=(0, 10))

        self.scan_btn = ttk.Button(actions, text="Scan / List", style="Ghost.TButton", command=lambda: self._start("list"))
        self.dry_btn = ttk.Button(actions, text="Dry Run", style="Ghost.TButton", command=lambda: self._start("dry"))
        self.apply_btn = ttk.Button(actions, text="Apply Changes", style="Accent.TButton", command=lambda: self._start("apply"))
        self.clear_btn = ttk.Button(actions, text="Clear Log", style="Ghost.TButton", command=self._clear_log)

        self.scan_btn.pack(side="left", padx=(0, 8))
        self.dry_btn.pack(side="left", padx=(0, 8))
        self.apply_btn.pack(side="left", padx=(0, 8))
        self.clear_btn.pack(side="right")

        # Log output
        log_card = ttk.Frame(root, style="Panel.TFrame", padding=10)
        log_card.pack(fill="both", expand=True)

        ttk.Label(log_card, text="Output Log", style="Header.TLabel").pack(anchor="w", pady=(0, 4))
        self.log_text = tk.Text(
            log_card,
            bg="#0B0E14",
            fg=THEME["text"],
            insertbackground=THEME["text"],
            relief="flat",
            font=self._mono_font,
            state="disabled",
            wrap="none",
            height=8,
        )
        y_scroll = ttk.Scrollbar(log_card, orient="vertical", command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=y_scroll.set)
        y_scroll.pack(side="right", fill="y")
        self.log_text.pack(fill="both", expand=True)

        self.log_text.tag_configure("ok", foreground=THEME["ok"])
        self.log_text.tag_configure("warn", foreground=THEME["warn"])
        self.log_text.tag_configure("err", foreground=THEME["err"])
        self.log_text.tag_configure("muted", foreground=THEME["muted"])

    def _pick_folder(self) -> None:
        chosen = filedialog.askdirectory(title="Select Xbox 360 package folder")
        if chosen:
            self.path_var.set(chosen)

    def _pick_file(self) -> None:
        chosen = filedialog.askopenfilename(title="Select STFS package file")
        if chosen:
            self.path_var.set(chosen)

    def _on_preset_selected(self, _event: object) -> None:
        key = self.preset_var.get()
        if key in gh.KNOWN_TITLE_IDS:
            tid, label = gh.KNOWN_TITLE_IDS[key]
            self.tid_var.set(f"0x{tid:08X}")
            self.name_var.set(label)

    def _clear_log(self) -> None:
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    def _append_log(self, line: str, tag: str | None = None) -> None:
        def _write() -> None:
            self.log_text.configure(state="normal")
            if tag:
                self.log_text.insert("end", line + "\n", tag)
            else:
                self.log_text.insert("end", line + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")

        self.after(0, _write)

    def _set_busy(self, busy: bool) -> None:
        state = "disabled" if busy else "normal"
        for btn in (self.scan_btn, self.dry_btn, self.apply_btn):
            btn.configure(state=state)

    def _start(self, mode: str) -> None:
        if self._worker and self._worker.is_alive():
            return

        raw_path = self.path_var.get().strip()
        if not raw_path:
            messagebox.showwarning("Missing Path", "Choose a file or folder first.")
            return

        tid_raw = self.tid_var.get().strip()
        name_raw = self.name_var.get().strip()

        new_tid: int | None = None
        if tid_raw:
            try:
                new_tid = gh.parse_title_id(tid_raw)
            except ValueError as exc:
                messagebox.showerror("Invalid Title ID", str(exc))
                return

        if mode in ("dry", "apply") and new_tid is None and not name_raw:
            messagebox.showwarning("Nothing to Update", "Enter a Title ID, a Title Name, or use Scan / List.")
            return

        new_name: str | None = name_raw or (gh.TITLE_ID_TO_NAME.get(new_tid) if new_tid is not None else None)
        if new_name and len(new_name.encode("utf-16-be")) > gh.TITLE_NAME_BYTE_LEN:
            messagebox.showerror("Name Too Long", f"Title Name exceeds {gh.TITLE_NAME_BYTE_LEN // 2} characters.")
            return

        self._set_busy(True)
        self._worker = threading.Thread(
            target=self._run_job,
            args=(mode, raw_path, self.recursive_var.get(), self.backup_var.get(), new_tid, new_name),
            daemon=True,
        )
        self._worker.start()

    def _run_job(
        self,
        mode: str,
        raw_path: str,
        recursive: bool,
        backup: bool,
        new_tid: int | None,
        new_name: str | None,
    ) -> None:
        updated = skipped = errors = 0
        try:
            targets = gh.collect_targets([raw_path], recursive)
            for path in targets:
                if not gh.is_stfs_file(path):
                    skipped += 1
                    continue
                try:
                    old_id, old_name = gh.read_metadata(path)
                    if mode == "list":
                        self._append_log(f"[INFO] {path.name}: ID=0x{old_id:08X} | Name={old_name!r}", "muted")
                        continue

                    id_changed = new_tid is not None and old_id != new_tid
                    name_changed = new_name is not None and old_name != new_name
                    if not id_changed and not name_changed:
                        self._append_log(f"[OK]   {path.name}: already ID=0x{old_id:08X} | Name={old_name!r}", "ok")
                        continue

                    target_id = new_tid if new_tid is not None else old_id
                    target_name = new_name if new_name is not None else old_name

                    if mode == "dry":
                        self._append_log(
                            f"[DRY]  {path.name}: 0x{old_id:08X}->0x{target_id:08X} | {old_name!r}->{target_name!r}",
                            "warn",
                        )
                        updated += 1
                    else:
                        gh.write_metadata(
                            path,
                            new_title_id=new_tid if id_changed else None,
                            new_title_name=new_name if name_changed else None,
                            backup=backup,
                        )
                        self._append_log(
                            f"[DONE] {path.name}: 0x{old_id:08X}->0x{target_id:08X} | {old_name!r}->{target_name!r}",
                            "ok",
                        )
                        updated += 1
                except Exception as exc:
                    errors += 1
                    self._append_log(f"[ERR]  {path.name}: {exc}", "err")

            summary = (
                f"Scanned {len(targets)} file(s) ({skipped} non-STFS skipped, {errors} error(s))."
                if mode == "list"
                else f"{'Would update' if mode == 'dry' else 'Updated'} {updated} file(s) "
                f"({skipped} non-STFS skipped, {errors} error(s))."
            )
            self._append_log(summary, "muted")
        finally:
            self.after(0, lambda: self._set_busy(False))


if __name__ == "__main__":
    try:
        GHSourceGUI().mainloop()
    except Exception:
        traceback.print_exc()
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("Startup Error", traceback.format_exc())
        except Exception:
            pass