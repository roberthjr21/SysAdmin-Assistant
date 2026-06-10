"""
Módulo: organizador.py
Organiza automáticamente archivos de una carpeta clasificándolos por extensión.
"""

import customtkinter as ctk
import os
import shutil
import logging
import threading
from pathlib import Path
from datetime import datetime
from tkinter import filedialog, messagebox

logger = logging.getLogger(__name__)

# ── Mapa de extensiones → carpeta destino ───────────────────────────────────
EXTENSION_MAP: dict[str, tuple[str, str]] = {
    # Documentos
    ".pdf":  ("Documentos", "PDF"),
    ".doc":  ("Documentos", "WORD"),
    ".docx": ("Documentos", "WORD"),
    ".xls":  ("Documentos", "EXCEL"),
    ".xlsx": ("Documentos", "EXCEL"),
    ".ppt":  ("Documentos", "POWERPOINT"),
    ".pptx": ("Documentos", "POWERPOINT"),
    ".txt":  ("Documentos", "TXT"),
    ".csv":  ("Documentos", "CSV"),
    # Imágenes
    ".jpg":  ("Imagenes", "JPG"),
    ".jpeg": ("Imagenes", "JPG"),
    ".png":  ("Imagenes", "PNG"),
    ".gif":  ("Imagenes", "GIF"),
    ".bmp":  ("Imagenes", "BMP"),
    ".svg":  ("Imagenes", "SVG"),
    ".webp": ("Imagenes", "WEBP"),
    # Videos
    ".mp4":  ("Videos", "MP4"),
    ".avi":  ("Videos", "AVI"),
    ".mkv":  ("Videos", "MKV"),
    ".mov":  ("Videos", "MOV"),
    ".wmv":  ("Videos", "WMV"),
    # Audio
    ".mp3":  ("Audio", "MP3"),
    ".wav":  ("Audio", "WAV"),
    ".flac": ("Audio", "FLAC"),
    ".aac":  ("Audio", "AAC"),
    # Código
    ".py":   ("Codigo", "Python"),
    ".js":   ("Codigo", "JavaScript"),
    ".html": ("Codigo", "HTML"),
    ".css":  ("Codigo", "CSS"),
    ".java": ("Codigo", "Java"),
    ".cpp":  ("Codigo", "CPP"),
    ".c":    ("Codigo", "C"),
    # Comprimidos
    ".zip":  ("Comprimidos", "ZIP"),
    ".rar":  ("Comprimidos", "RAR"),
    ".7z":   ("Comprimidos", "7Z"),
    ".tar":  ("Comprimidos", "TAR"),
    ".gz":   ("Comprimidos", "GZ"),
    # Ejecutables
    ".exe":  ("Ejecutables", "EXE"),
    ".msi":  ("Ejecutables", "MSI"),
}


class OrganizadorFrame(ctk.CTkFrame):
    """Frame del organizador automático de archivos."""

    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._carpeta_origen: str = ""
        self._organizando = False

        self._build_header()
        self._build_controls()
        self._build_preview()
        self._build_log()

    # ── Cabecera ──────────────────────────────────────────────────────────
    def _build_header(self):
        h = ctk.CTkFrame(self, fg_color="#16213e", height=64, corner_radius=0)
        h.grid(row=0, column=0, sticky="ew")
        h.grid_propagate(False)
        ctk.CTkLabel(
            h, text="📁  Organizador de Archivos",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#4fc3f7"
        ).pack(side="left", padx=24, pady=16)

    # ── Panel de controles ────────────────────────────────────────────────
    def _build_controls(self):
        ctrl = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=12)
        ctrl.grid(row=1, column=0, sticky="ew", padx=16, pady=(12, 8))
        ctrl.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(ctrl, text="Carpeta a organizar:",
                     font=ctk.CTkFont(size=13), text_color="#94a3b8"
                     ).grid(row=0, column=0, padx=16, pady=(16, 6), sticky="w")

        path_row = ctk.CTkFrame(ctrl, fg_color="transparent")
        path_row.grid(row=1, column=0, columnspan=3, padx=16, pady=(0, 16), sticky="ew")
        path_row.grid_columnconfigure(0, weight=1)

        self.path_entry = ctk.CTkEntry(
            path_row, placeholder_text="Selecciona una carpeta...",
            height=38, font=ctk.CTkFont(size=12)
        )
        self.path_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ctk.CTkButton(
            path_row, text="📂 Explorar", width=110, height=38,
            command=self._seleccionar_carpeta,
            fg_color="#1e3a5f", hover_color="#2d5a8e"
        ).grid(row=0, column=1)

        ctk.CTkButton(
            path_row, text="🔍 Vista Previa", width=130, height=38,
            command=self._vista_previa,
            fg_color="#064e3b", hover_color="#065f46"
        ).grid(row=0, column=2, padx=(8, 0))

        btn_row = ctk.CTkFrame(ctrl, fg_color="transparent")
        btn_row.grid(row=2, column=0, columnspan=3, padx=16, pady=(0, 16), sticky="ew")

        self.btn_organizar = ctk.CTkButton(
            btn_row, text="⚡ Organizar Ahora", height=42,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._organizar,
            fg_color="#7c3aed", hover_color="#6d28d9"
        )
        self.btn_organizar.pack(side="left")

        self.progress_bar = ctk.CTkProgressBar(btn_row, height=8, corner_radius=4)
        self.progress_bar.pack(side="left", padx=16, fill="x", expand=True)
        self.progress_bar.set(0)

        self.progress_label = ctk.CTkLabel(
            btn_row, text="0%", font=ctk.CTkFont(size=12), text_color="#94a3b8", width=40
        )
        self.progress_label.pack(side="left")

    # ── Área de vista previa ──────────────────────────────────────────────
    def _build_preview(self):
        frame = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=12)
        frame.grid(row=2, column=0, sticky="nsew", padx=16, pady=4)
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            frame, text="📋 Vista previa de clasificación",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#4fc3f7"
        ).grid(row=0, column=0, padx=16, pady=(12, 6), sticky="w")

        self.preview_text = ctk.CTkTextbox(
            frame, font=ctk.CTkFont(family="Consolas", size=12),
            fg_color="#0f172a", text_color="#e2e8f0", corner_radius=8
        )
        self.preview_text.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

    # ── Log de operaciones ────────────────────────────────────────────────
    def _build_log(self):
        frame = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=12, height=120)
        frame.grid(row=3, column=0, sticky="ew", padx=16, pady=(4, 16))
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_propagate(False)

        ctk.CTkLabel(
            frame, text="📝 Registro de actividad",
            font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748b"
        ).grid(row=0, column=0, padx=16, pady=(8, 4), sticky="w")

        self.log_text = ctk.CTkTextbox(
            frame, font=ctk.CTkFont(family="Consolas", size=11),
            fg_color="#0f172a", text_color="#94a3b8", corner_radius=6
        )
        self.log_text.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 10))
        frame.grid_rowconfigure(1, weight=1)

    # ── Acciones ──────────────────────────────────────────────────────────
    def _seleccionar_carpeta(self):
        carpeta = filedialog.askdirectory(title="Seleccionar carpeta a organizar")
        if carpeta:
            self._carpeta_origen = carpeta
            self.path_entry.delete(0, "end")
            self.path_entry.insert(0, carpeta)
            self._log(f"Carpeta seleccionada: {carpeta}")

    def _vista_previa(self):
        if not self._carpeta_origen or not os.path.isdir(self._carpeta_origen):
            messagebox.showwarning("Aviso", "Selecciona una carpeta válida.")
            return

        plan = self._generar_plan(self._carpeta_origen)
        self.preview_text.configure(state="normal")
        self.preview_text.delete("1.0", "end")

        if not plan:
            self.preview_text.insert("end", "No se encontraron archivos para organizar.")
        else:
            total = sum(len(v) for v in plan.values())
            self.preview_text.insert("end", f"Se moverán {total} archivos:\n\n")
            for dest, archivos in sorted(plan.items()):
                self.preview_text.insert("end", f"📂 {dest}/  ({len(archivos)} archivos)\n")
                for f in archivos[:5]:
                    self.preview_text.insert("end", f"    • {f}\n")
                if len(archivos) > 5:
                    self.preview_text.insert("end", f"    ... y {len(archivos)-5} más\n")
                self.preview_text.insert("end", "\n")

        self.preview_text.configure(state="disabled")

    def _generar_plan(self, carpeta: str) -> dict[str, list[str]]:
        """Devuelve un mapa destino → lista de nombres de archivo."""
        plan: dict[str, list[str]] = {}
        for item in Path(carpeta).iterdir():
            if item.is_file():
                ext = item.suffix.lower()
                if ext in EXTENSION_MAP:
                    cat, sub = EXTENSION_MAP[ext]
                    key = f"{cat}/{sub}"
                else:
                    key = "Otros"
                plan.setdefault(key, []).append(item.name)
        return plan

    def _organizar(self):
        if self._organizando:
            return
        if not self._carpeta_origen or not os.path.isdir(self._carpeta_origen):
            messagebox.showwarning("Aviso", "Selecciona una carpeta válida.")
            return
        self._organizando = True
        self.btn_organizar.configure(state="disabled", text="Organizando...")
        threading.Thread(target=self._run_organizar, daemon=True).start()

    def _run_organizar(self):
        carpeta = Path(self._carpeta_origen)
        archivos = [f for f in carpeta.iterdir() if f.is_file()]
        total = len(archivos)
        movidos = 0
        errores = 0

        self._log(f"\n[{datetime.now().strftime('%H:%M:%S')}] Iniciando organización de {total} archivos...")

        for i, archivo in enumerate(archivos, 1):
            try:
                ext = archivo.suffix.lower()
                if ext in EXTENSION_MAP:
                    cat, sub = EXTENSION_MAP[ext]
                    destino = carpeta / cat / sub
                else:
                    destino = carpeta / "Otros"

                destino.mkdir(parents=True, exist_ok=True)
                dest_file = destino / archivo.name

                # Evitar sobreescritura
                if dest_file.exists():
                    stem = archivo.stem
                    suf  = archivo.suffix
                    counter = 1
                    while dest_file.exists():
                        dest_file = destino / f"{stem}_{counter}{suf}"
                        counter += 1

                shutil.move(str(archivo), str(dest_file))
                movidos += 1
                self._log(f"  ✓ {archivo.name} → {dest_file.relative_to(carpeta)}")
            except Exception as e:
                errores += 1
                self._log(f"  ✗ Error con {archivo.name}: {e}")
                logger.error(f"Error al mover {archivo.name}: {e}")

            progreso = i / total if total else 1
            self.after(0, lambda p=progreso: self._update_progress(p))

        self.after(0, lambda: self._finalizar_organizacion(movidos, errores))

    def _update_progress(self, value: float):
        self.progress_bar.set(value)
        self.progress_label.configure(text=f"{int(value*100)}%")

    def _finalizar_organizacion(self, movidos: int, errores: int):
        self._organizando = False
        self.btn_organizar.configure(state="normal", text="⚡ Organizar Ahora")
        self.progress_bar.set(1)
        self.progress_label.configure(text="100%")
        msg = f"\n✅ Organización completada: {movidos} archivos movidos, {errores} errores."
        self._log(msg)
        logger.info(f"Organización completada: {movidos} archivos movidos, {errores} errores.")
        messagebox.showinfo("Completado", f"Organización finalizada.\n{movidos} archivos movidos.\n{errores} errores.")

    def _log(self, msg: str):
        """Agrega una línea al log de actividad en el hilo principal."""
        def _insert():
            self.log_text.configure(state="normal")
            self.log_text.insert("end", msg + "\n")
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
        self.after(0, _insert)

    # ── Método público para automatización ───────────────────────────────
    def organizar_carpeta(self, carpeta: str):
        """Permite que el módulo de automatización invoque la organización."""
        self._carpeta_origen = carpeta
        self.path_entry.delete(0, "end")
        self.path_entry.insert(0, carpeta)
        self._organizar()
