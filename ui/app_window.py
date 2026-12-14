from typing import Optional, Tuple
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk

from models.tree_node import TreeNode
from core.scanner import DirectoryScanner
from core.exporter import MarkdownExporter
from core.preset import PresetManager


class FolderTreeApp(ctk.CTk):
    """Jendela utama aplikasi desktop berbasis CustomTkinter."""

    def __init__(self) -> None:
        super().__init__()

        self.title("Markdown Folder Tree Generator")
        self.geometry("1150x720")
        self.minsize(860, 560)

        ctk.set_appearance_mode("System")
        ctk.set_default_color_theme("blue")

        self.scanner = DirectoryScanner()
        self.node_widgets: dict[str, Tuple[ctk.CTkFrame, ctk.BooleanVar]] = {}
        self._search_after_id: Optional[str] = None
        self._render_job_id: Optional[str] = None

        self._setup_layout()

    def _setup_layout(self) -> None:
        self.grid_columnconfigure(0, weight=1, uniform="panel")
        self.grid_columnconfigure(1, weight=1, uniform="panel")
        self.grid_rowconfigure(1, weight=1)

        # --- TOP BAR ---
        top_bar = ctk.CTkFrame(self, corner_radius=8)
        top_bar.grid(row=0, column=0, columnspan=2, sticky="ew", padx=12, pady=(12, 6))
        top_bar.grid_columnconfigure(1, weight=1)

        ctk.CTkButton(
            top_bar,
            text="📁 Pilih Folder",
            width=130,
            font=ctk.CTkFont(weight="bold"),
            command=self._on_select_folder,
        ).grid(row=0, column=0, padx=10, pady=10)

        self.lbl_selected_path = ctk.CTkLabel(
            top_bar,
            text="Belum ada folder yang dipilih...",
            anchor="w",
            text_color=("gray30", "gray75"),
        )
        self.lbl_selected_path.grid(row=0, column=1, sticky="ew", padx=6, pady=10)

        ctk.CTkOptionMenu(
            top_bar,
            values=["System", "Dark", "Light"],
            width=105,
            command=ctk.set_appearance_mode,
        ).grid(row=0, column=2, padx=10, pady=10)

        # --- PANEL KIRI: INTERACTIVE TREE VIEW ---
        left_panel = ctk.CTkFrame(self, corner_radius=8)
        left_panel.grid(row=1, column=0, sticky="nsew", padx=(12, 6), pady=(6, 12))
        left_panel.grid_columnconfigure(0, weight=1)
        left_panel.grid_rowconfigure(3, weight=1)

        # Search Box
        search_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        search_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 4))
        search_frame.grid_columnconfigure(0, weight=1)

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._on_search_changed)
        ctk.CTkEntry(
            search_frame,
            placeholder_text="🔍 Cari file atau folder (real-time)...",
            textvariable=self.search_var,
        ).grid(row=0, column=0, sticky="ew")

        ctk.CTkButton(
            search_frame,
            text="✕",
            width=32,
            fg_color="transparent",
            border_width=1,
            text_color=("gray20", "gray80"),
            command=lambda: self.search_var.set(""),
        ).grid(row=0, column=1, padx=(6, 0))

        # Action Buttons
        action_bar = ctk.CTkFrame(left_panel, fg_color="transparent")
        action_bar.grid(row=1, column=0, sticky="ew", padx=10, pady=4)

        ctk.CTkButton(
            action_bar, text="Select All", width=90, height=28, command=self._on_select_all
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            action_bar, text="Deselect All", width=95, height=28, command=self._on_deselect_all
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            action_bar,
            text="Uncheck Folder Sistem",
            width=155,
            height=28,
            fg_color=("#D97706", "#B45309"),
            hover_color=("#B45309", "#92400E"),
            command=self._on_uncheck_system,
        ).pack(side="left")

        # Statistik & Preset Bar
        stats_preset_bar = ctk.CTkFrame(left_panel, fg_color="transparent")
        stats_preset_bar.grid(row=2, column=0, sticky="ew", padx=10, pady=(2, 6))
        stats_preset_bar.grid_columnconfigure(0, weight=1)

        self.lbl_stats = ctk.CTkLabel(
            stats_preset_bar,
            text="Terpilih: 0 folder, 0 file",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        )
        self.lbl_stats.grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            stats_preset_bar,
            text="Save Preset",
            width=90,
            height=26,
            fg_color="transparent",
            border_width=1,
            text_color=("gray15", "gray85"),
            command=self._on_save_preset,
        ).grid(row=0, column=1, padx=4)

        ctk.CTkButton(
            stats_preset_bar,
            text="Load Preset",
            width=90,
            height=26,
            fg_color="transparent",
            border_width=1,
            text_color=("gray15", "gray85"),
            command=self._on_load_preset,
        ).grid(row=0, column=2)

        # Scrollable Tree Container
        self.tree_scroll = ctk.CTkScrollableFrame(left_panel, corner_radius=6)
        self.tree_scroll.grid(row=3, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.tree_scroll.grid_columnconfigure(0, weight=1)

        # --- PANEL KANAN: LIVE PREVIEW & EXPORT ---
        right_panel = ctk.CTkFrame(self, corner_radius=8)
        right_panel.grid(row=1, column=1, sticky="nsew", padx=(6, 12), pady=(6, 12))
        right_panel.grid_columnconfigure(0, weight=1)
        right_panel.grid_rowconfigure(1, weight=1)

        preview_header = ctk.CTkFrame(right_panel, fg_color="transparent")
        preview_header.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 6))
        preview_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            preview_header,
            text="Live Markdown Preview (.md)",
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w")

        self.lbl_status_notif = ctk.CTkLabel(
            preview_header,
            text="",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=("#15803D", "#4ADE80"),
        )
        self.lbl_status_notif.grid(row=0, column=1, padx=8)

        ctk.CTkButton(
            preview_header,
            text="Copy to Clipboard",
            width=130,
            height=28,
            command=self._on_copy_clipboard,
        ).grid(row=0, column=2, padx=(4, 6))

        ctk.CTkButton(
            preview_header,
            text="Save as .md",
            width=110,
            height=28,
            fg_color=("#16A34A", "#15803D"),
            hover_color=("#15803D", "#166534"),
            command=self._on_save_markdown,
        ).grid(row=0, column=3)

        self.preview_box = ctk.CTkTextbox(
            right_panel,
            font=ctk.CTkFont(family="Consolas", size=13),
            wrap="none",
        )
        self.preview_box.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self._update_preview_and_stats()

    def _on_select_folder(self) -> None:
        folder_path = filedialog.askdirectory(title="Pilih Folder Proyek")
        if not folder_path:
            return

        self.lbl_selected_path.configure(text=folder_path)
        self.search_var.set("")
        self.scanner.load_directory(folder_path)
        self._render_tree_batched()
        self._update_preview_and_stats()

    def _render_tree_batched(self) -> None:
        if self._render_job_id is not None:
            self.after_cancel(self._render_job_id)
            self._render_job_id = None

        for widget in self.tree_scroll.winfo_children():
            widget.destroy()
        self.node_widgets.clear()

        if not self.scanner.root:
            return

        root_frame = ctk.CTkFrame(self.tree_scroll, fg_color="transparent")
        root_frame.pack(fill="x", pady=(2, 4))
        ctk.CTkLabel(
            root_frame,
            text=f"📂 {self.scanner.root.name}/",
            font=ctk.CTkFont(weight="bold", size=13),
            anchor="w",
        ).pack(side="left", padx=4)

        nodes = self.scanner.flat_nodes
        batch_size = 60

        def render_chunk(start_idx: int) -> None:
            end_idx = min(start_idx + batch_size, len(nodes))
            for i in range(start_idx, end_idx):
                node = nodes[i]
                row_frame = ctk.CTkFrame(self.tree_scroll, fg_color="transparent")
                if node.visible:
                    row_frame.pack(fill="x", pady=1)

                indent_px = (node.depth - 1) * 20 + 8
                var = tk.BooleanVar(value=node.checked)
                icon = "📁" if node.is_dir else "📄"

                cb = ctk.CTkCheckBox(
                    row_frame,
                    text=f"{icon} {node.name}",
                    variable=var,
                    checkbox_width=18,
                    checkbox_height=18,
                    font=ctk.CTkFont(size=12, weight="bold" if node.is_dir else "normal"),
                    command=lambda n=node, v=var: self._on_checkbox_toggled(n, v),
                )
                cb.pack(side="left", padx=(indent_px, 4))
                self.node_widgets[node.rel_path] = (row_frame, var)

            self.update_idletasks()
            if end_idx < len(nodes):
                self._render_job_id = self.after(10, lambda: render_chunk(end_idx))
            else:
                self._render_job_id = None

        render_chunk(0)

    def _on_checkbox_toggled(self, node: TreeNode, var: tk.BooleanVar) -> None:
        new_state = var.get()
        node.set_checked_recursive(new_state)
        if new_state:
            node.update_ancestors_state()

        self._sync_all_checkbox_vars()
        self._update_preview_and_stats()

    def _sync_all_checkbox_vars(self) -> None:
        for node in self.scanner.flat_nodes:
            if node.rel_path in self.node_widgets:
                _, var = self.node_widgets[node.rel_path]
                if var.get() != node.checked:
                    var.set(node.checked)

    def _on_search_changed(self, *args) -> None:
        if self._search_after_id is not None:
            self.after_cancel(self._search_after_id)
        self._search_after_id = self.after(150, self._apply_search_visibility)

    def _apply_search_visibility(self) -> None:
        if not self.scanner.root:
            return

        self.scanner.apply_search_filter(self.search_var.get())

        for node in self.scanner.flat_nodes:
            if node.rel_path in self.node_widgets:
                row_frame, _ = self.node_widgets[node.rel_path]
                row_frame.pack_forget()

        for node in self.scanner.flat_nodes:
            if node.visible and node.rel_path in self.node_widgets:
                row_frame, _ = self.node_widgets[node.rel_path]
                row_frame.pack(fill="x", pady=1)

    def _on_select_all(self) -> None:
        if not self.scanner.root:
            return
        self.scanner.select_all(True)
        self._sync_all_checkbox_vars()
        self._update_preview_and_stats()

    def _on_deselect_all(self) -> None:
        if not self.scanner.root:
            return
        self.scanner.select_all(False)
        self._sync_all_checkbox_vars()
        self._update_preview_and_stats()

    def _on_uncheck_system(self) -> None:
        if not self.scanner.root:
            return
        self.scanner.uncheck_system_folders()
        self._sync_all_checkbox_vars()
        self._update_preview_and_stats()

    def _update_preview_and_stats(self) -> None:
        stats = self.scanner.get_stats()
        self.lbl_stats.configure(text=f"Terpilih: {stats[0]} folder, {stats[1]} file")

        md_content = MarkdownExporter.generate_markdown(self.scanner.root, stats)
        self.preview_box.configure(state="normal")
        self.preview_box.delete("1.0", "end")
        self.preview_box.insert("1.0", md_content)
        self.preview_box.configure(state="disabled")

    def _on_save_preset(self) -> None:
        if not self.scanner.root:
            messagebox.showwarning("Peringatan", "Pilih folder proyek terlebih dahulu.")
            return

        file_path = filedialog.asksaveasfilename(
            title="Simpan Konfigurasi Preset",
            defaultextension=".json",
            filetypes=[("JSON Files", "*.json")],
            initialfile=f"{self.scanner.root.name}_preset.json",
        )
        if not file_path:
            return

        try:
            PresetManager.save_preset(file_path, self.scanner)
            self._show_status_notification("✓ Preset tersimpan!")
        except OSError as exc:
            messagebox.showerror("Error", f"Gagal menyimpan preset:\n{exc}")

    def _on_load_preset(self) -> None:
        if not self.scanner.root:
            messagebox.showwarning("Peringatan", "Pilih folder proyek terlebih dahulu.")
            return

        file_path = filedialog.askopenfilename(
            title="Muat Konfigurasi Preset",
            filetypes=[("JSON Files", "*.json")],
        )
        if not file_path:
            return

        try:
            PresetManager.load_preset(file_path, self.scanner)
            self._sync_all_checkbox_vars()
            self._update_preview_and_stats()
            self._show_status_notification("✓ Preset dimuat!")
        except Exception as exc:
            messagebox.showerror("Error", f"Gagal memuat preset:\n{exc}")

    def _on_copy_clipboard(self) -> None:
        md_content = MarkdownExporter.generate_markdown(
            self.scanner.root, self.scanner.get_stats()
        )
        self.clipboard_clear()
        self.clipboard_append(md_content)
        self.update()
        self._show_status_notification("✓ Tersalin ke Clipboard!")

    def _on_save_markdown(self) -> None:
        if not self.scanner.root:
            messagebox.showwarning("Peringatan", "Pilih folder proyek terlebih dahulu.")
            return

        file_path = filedialog.asksaveasfilename(
            title="Simpan Struktur Direktori sebagai Markdown",
            defaultextension=".md",
            filetypes=[("Markdown Files", "*.md"), ("All Files", "*.*")],
            initialfile=f"{self.scanner.root.name}_structure.md",
        )
        if not file_path:
            return

        try:
            md_content = MarkdownExporter.generate_markdown(
                self.scanner.root, self.scanner.get_stats()
            )
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(md_content)
            self._show_status_notification("✓ File .md tersimpan!")
        except OSError as exc:
            messagebox.showerror("Error", f"Gagal menyimpan file Markdown:\n{exc}")

    def _show_status_notification(self, message: str) -> None:
        self.lbl_status_notif.configure(text=message)
        self.after(2500, lambda: self.lbl_status_notif.configure(text=""))
