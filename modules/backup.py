"""
Módulo: backup.py
Realiza copias de seguridad con registro de historial y log de operaciones.
"""

import customtkinter as ctk
import shutil
import os
import logging
import threading
from pathlib import Path
from datetime import datetime
from tkinter import filedialog, messagebox

logger = logging.getLogger(__name__)

LOG_FILE = os.path.join("logs", "backup_historial.log")


class BackupFrame(ctk.CTkFrame):
    """Frame del módulo de copias de seguridad."""

    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._origen:  str = ""
        self._destino: str = ""
        self._en_proceso = False

        self._build_header()
        self._build_controls()
        self._build_log_area()

    # ── Cabecera ──────────────────────────────────────────────────────────
    def _build_header(self):
        h = ctk.CTkFrame(self, fg_color="#16213e", height=64, corner_radius=0)
        h.grid(row=0, column=0, sticky="ew")
        h.grid_propagate(False)
        ctk.CTkLabel(
            h, text="💾  Copias de Seguridad",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#4fc3f7"
        ).pack(side="left", padx=24, pady=16)

    # ── Panel de controles ────────────────────────────────────────────────
    def _build_controls(self):
        ctrl = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=12)
        ctrl.grid(row=1, column=0, sticky="ew", padx=16, pady=(12, 8))
        ctrl.grid_columnconfigure(1, weight=1)

        # ─ Origen ─────────────────────────────────────────────────────
        ctk.CTkLabel(ctrl, text="📂 Carpeta origen:",
                     font=ctk.CTkFont(size=13), text_color="#94a3b8"
                     ).grid(row=0, column=0, padx=16, pady=(16, 4), sticky="w")

        orig_row = ctk.CTkFrame(ctrl, fg_color="transparent")
        orig_row.grid(row=1, column=0, columnspan=2, padx=16, pady=(0, 8), sticky="ew")
        orig_row.grid_columnconfigure(0, weight=1)

        self.entry_origen = ctk.CTkEntry(
            orig_row, placeholder_text="Carpeta a respaldar...", height=38
        )
        self.entry_origen.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ctk.CTkButton(
            orig_row, text="Explorar", width=90, height=38,
            command=self._sel_origen,
            fg_color="#1e3a5f", hover_color="#2d5a8e"
        ).grid(row=0, column=1)

        # ─ Destino ────────────────────────────────────────────────────
        ctk.CTkLabel(ctrl, text="💾 Carpeta destino:",
                     font=ctk.CTkFont(size=13), text_color="#94a3b8"
                     ).grid(row=2, column=0, padx=16, pady=(8, 4), sticky="w")

        dest_row = ctk.CTkFrame(ctrl, fg_color="transparent")
        dest_row.grid(row=3, column=0, columnspan=2, padx=16, pady=(0, 16), sticky="ew")
        dest_row.grid_columnconfigure(0, weight=1)

        self.entry_destino = ctk.CTkEntry(
            dest_row, placeholder_text="Carpeta destino del backup...", height=38
        )
        self.entry_destino.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        ctk.CTkButton(
            dest_row, text="Explorar", width=90, height=38,
            command=self._sel_destino,
            fg_color="#1e3a5f", hover_color="#2d5a8e"
        ).grid(row=0, column=1)

        # ─ Botón + barra ──────────────────────────────────────────────
        btn_row = ctk.CTkFrame(ctrl, fg_color="transparent")
        btn_row.grid(row=4, column=0, columnspan=2, padx=16, pady=(0, 16), sticky="ew")

        self.btn_backup = ctk.CTkButton(
            btn_row, text="▶ Iniciar Backup", height=42,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._iniciar_backup,
            fg_color="#065f46", hover_color="#047857"
        )
        self.btn_backup.pack(side="left")

        self.progress = ctk.CTkProgressBar(btn_row, height=8, corner_radius=4)
        self.progress.pack(side="left", padx=16, fill="x", expand=True)
        self.progress.set(0)

        self.pct_label = ctk.CTkLabel(
            btn_row, text="0%", font=ctk.CTkFont(size=12), text_color="#94a3b8", width=40
        )
        self.pct_label.pack(side="left")

        # ─ Estadísticas ───────────────────────────────────────────────
        stats_row = ctk.CTkFrame(ctrl, fg_color="#0f172a", corner_radius=8)
        stats_row.grid(row=5, column=0, columnspan=2, padx=16, pady=(0, 16), sticky="ew")
        stats_row.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.stat_archivos  = self._stat_widget(stats_row, "Archivos",   "0",  0)
        self.stat_tamano    = self._stat_widget(stats_row, "Tamaño",     "0 B", 1)
        self.stat_duracion  = self._stat_widget(stats_row, "Duración",   "--",  2)
        self.stat_ultimo    = self._stat_widget(stats_row, "Último backup", "Nunca", 3)

    def _stat_widget(self, parent, label, value, col):
        f = ctk.CTkFrame(parent, fg_color="transparent")
        f.grid(row=0, column=col, padx=12, pady=12, sticky="ew")
        ctk.CTkLabel(f, text=label, font=ctk.CTkFont(size=11),
                     text_color="#64748b").pack()
        val = ctk.CTkLabel(f, text=value,
                           font=ctk.CTkFont(size=16, weight="bold"),
                           text_color="#4fc3f7")
        val.pack()
        return val

    # ── Área de log ───────────────────────────────────────────────────────
    def _build_log_area(self):
        frame = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=12)
        frame.grid(row=2, column=0, sticky="nsew", padx=16, pady=(4, 16))
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(frame, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 6))

        ctk.CTkLabel(
            top, text="📋 Historial de backups",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#4fc3f7"
        ).pack(side="left")

        ctk.CTkButton(
            top, text="🗑 Limpiar", width=90, height=28,
            command=self._limpiar_log,
            fg_color="#374151", hover_color="#4b5563"
        ).pack(side="right")

        self.log_box = ctk.CTkTextbox(
            frame, font=ctk.CTkFont(family="Consolas", size=12),
            fg_color="#0f172a", text_color="#e2e8f0", corner_radius=8
        )
        self.log_box.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

        # Cargar historial existente
        self._cargar_historial()

    # ── Acciones ──────────────────────────────────────────────────────────
    def _sel_origen(self):
        d = filedialog.askdirectory(title="Seleccionar carpeta origen")
        if d:
            self._origen = d
            self.entry_origen.delete(0, "end")
            self.entry_origen.insert(0, d)

    def _sel_destino(self):
        d = filedialog.askdirectory(title="Seleccionar carpeta destino")
        if d:
            self._destino = d
            self.entry_destino.delete(0, "end")
            self.entry_destino.insert(0, d)

    def _iniciar_backup(self):
        if self._en_proceso:
            return
        self._origen  = self.entry_origen.get().strip()
        self._destino = self.entry_destino.get().strip()

        if not self._origen or not os.path.isdir(self._origen):
            messagebox.showwarning("Aviso", "Selecciona una carpeta origen válida.")
            return
        if not self._destino:
            messagebox.showwarning("Aviso", "Selecciona una carpeta destino.")
            return

        self._en_proceso = True
        self.btn_backup.configure(state="disabled", text="Copiando...")
        self.progress.set(0)
        threading.Thread(target=self._run_backup, daemon=True).start()

    def _run_backup(self):
        inicio = datetime.now()
        origen  = Path(self._origen)
        ts      = inicio.strftime("%Y%m%d_%H%M%S")
        nombre  = f"backup_{origen.name}_{ts}"
        destino = Path(self._destino) / nombre

        try:
            archivos = list(origen.rglob("*"))
            archivos_solo = [f for f in archivos if f.is_file()]
            total = len(archivos_solo)
            copiados = 0
            tamano_total = 0

            self._log(f"\n[{inicio.strftime('%d/%m/%Y %H:%M:%S')}] Iniciando backup...")
            self._log(f"  Origen:  {origen}")
            self._log(f"  Destino: {destino}")
            self._log(f"  Archivos: {total}")

            destino.mkdir(parents=True, exist_ok=True)

            for archivo in archivos_solo:
                try:
                    relativo = archivo.relative_to(origen)
                    dest_file = destino / relativo
                    dest_file.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(str(archivo), str(dest_file))
                    tamano_total += archivo.stat().st_size
                    copiados += 1
                    self._log(f"  ✓ {relativo}")
                except Exception as e:
                    self._log(f"  ✗ Error: {archivo.name}: {e}")
                    logger.error(f"Error copiando {archivo}: {e}")

                prog = copiados / total if total else 1
                self.after(0, lambda p=prog: self._upd_progress(p))

            fin      = datetime.now()
            duracion = (fin - inicio).seconds
            self.after(0, lambda: self._finalizar(copiados, tamano_total, duracion, destino))

        except Exception as e:
            logger.error(f"Error en backup: {e}")
            self.after(0, lambda: messagebox.showerror("Error", str(e)))
            self.after(0, self._reset_btn)

    def _upd_progress(self, val: float):
        self.progress.set(val)
        self.pct_label.configure(text=f"{int(val*100)}%")

    def _finalizar(self, copiados: int, tamano: int, duracion: int, destino: Path):
        self._en_proceso = False
        self.btn_backup.configure(state="normal", text="▶ Iniciar Backup")
        self.progress.set(1)
        self.pct_label.configure(text="100%")

        self.stat_archivos.configure(text=str(copiados))
        self.stat_tamano.configure(text=self._fmt(tamano))
        self.stat_duracion.configure(text=f"{duracion}s")
        self.stat_ultimo.configure(text=datetime.now().strftime("%d/%m %H:%M"))

        resumen = (
            f"\n✅ Backup completado: {copiados} archivos · "
            f"{self._fmt(tamano)} · {duracion}s\n"
            f"   Guardado en: {destino}\n"
        )
        self._log(resumen)
        self._guardar_historial(copiados, tamano, duracion, str(destino))
        logger.info(f"Backup completado: {copiados} archivos en {duracion}s")
        messagebox.showinfo("Backup completado",
                            f"✅ {copiados} archivos copiados\n{self._fmt(tamano)}\n{duracion} segundos")

    def _reset_btn(self):
        self._en_proceso = False
        self.btn_backup.configure(state="normal", text="▶ Iniciar Backup")

    # ── Log / Historial ───────────────────────────────────────────────────
    def _log(self, msg: str):
        def _insert():
            self.log_box.configure(state="normal")
            self.log_box.insert("end", msg + "\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")
        self.after(0, _insert)

    def _guardar_historial(self, archivos: int, tamano: int, duracion: int, destino: str):
        os.makedirs("logs", exist_ok=True)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(
                f"{datetime.now().strftime('%d/%m/%Y %H:%M:%S')} | "
                f"Archivos: {archivos} | Tamaño: {self._fmt(tamano)} | "
                f"Duración: {duracion}s | Destino: {destino}\n"
            )

    def _cargar_historial(self):
        if not os.path.exists(LOG_FILE):
            return
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                contenido = f.read()
            self.log_box.configure(state="normal")
            self.log_box.insert("end", "=== Historial de backups ===\n" + contenido)
            self.log_box.see("end")
            self.log_box.configure(state="disabled")
        except Exception as e:
            logger.warning(f"No se pudo cargar historial: {e}")

    def _limpiar_log(self):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

    # ── Método público para automatización ───────────────────────────────
    def ejecutar_backup(self, origen: str, destino: str):
        self.entry_origen.delete(0, "end")
        self.entry_origen.insert(0, origen)
        self.entry_destino.delete(0, "end")
        self.entry_destino.insert(0, destino)
        self._origen  = origen
        self._destino = destino
        self._iniciar_backup()

    @staticmethod
    def _fmt(n: int) -> str:
        for u in ("B", "KB", "MB", "GB"):
            if n < 1024:
                return f"{n:.1f} {u}"
            n //= 1024
        return f"{n:.1f} TB"