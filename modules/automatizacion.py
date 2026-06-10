"""
Módulo: automatizacion.py
Permite programar tareas automáticas: backups, reportes y organización de archivos.
Usa la librería `schedule` ejecutada en un hilo daemon compartido.
"""

import customtkinter as ctk
import schedule
import threading
import logging
import os
from datetime import datetime
from tkinter import filedialog, messagebox

logger = logging.getLogger(__name__)

LOG_AUTO = os.path.join("logs", "automatizacion.log")


class AutomatizacionFrame(ctk.CTkFrame):
    """Frame del módulo de automatización de tareas."""

    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Referencias a otros frames (se asignan desde main si es necesario)
        self._ref_backup     = None
        self._ref_reportes   = None
        self._ref_organizador = None

        self._tareas_activas: list[dict] = []

        self._build_header()
        self._build_tabs()
        self._build_log()

    # ── Cabecera ──────────────────────────────────────────────────────────
    def _build_header(self):
        h = ctk.CTkFrame(self, fg_color="#16213e", height=64, corner_radius=0)
        h.grid(row=0, column=0, sticky="ew")
        h.grid_propagate(False)
        ctk.CTkLabel(
            h, text="⏰  Automatización de Tareas",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#4fc3f7"
        ).pack(side="left", padx=24, pady=16)

    # ── Pestañas de tareas ────────────────────────────────────────────────
    def _build_tabs(self):
        tabs = ctk.CTkTabview(self, fg_color="#16213e", corner_radius=12)
        tabs.grid(row=1, column=0, sticky="ew", padx=16, pady=(12, 8))

        tabs.add("💾 Backup Automático")
        tabs.add("📄 Reporte Automático")
        tabs.add("📁 Organización Automática")
        tabs.add("📋 Tareas Programadas")

        self._build_tab_backup(tabs.tab("💾 Backup Automático"))
        self._build_tab_reporte(tabs.tab("📄 Reporte Automático"))
        self._build_tab_organizar(tabs.tab("📁 Organización Automática"))
        self._build_tab_lista(tabs.tab("📋 Tareas Programadas"))

    # ── Tab Backup ────────────────────────────────────────────────────────
    def _build_tab_backup(self, tab):
        tab.grid_columnconfigure(0, weight=1)

        self.bk_origen_var  = ctk.StringVar()
        self.bk_destino_var = ctk.StringVar()
        self.bk_intervalo   = ctk.StringVar(value="Cada hora")
        self.bk_hora        = ctk.StringVar(value="02:00")

        self._path_row(tab, "📂 Carpeta origen:",  self.bk_origen_var,  self._sel_bk_origen,  0)
        self._path_row(tab, "💾 Carpeta destino:", self.bk_destino_var, self._sel_bk_destino, 2)

        ctk.CTkLabel(tab, text="⏱ Frecuencia:", font=ctk.CTkFont(size=13),
                     text_color="#94a3b8").grid(row=4, column=0, padx=16, pady=(8, 4), sticky="w")

        freq_row = ctk.CTkFrame(tab, fg_color="transparent")
        freq_row.grid(row=5, column=0, padx=16, pady=(0, 12), sticky="ew")

        ctk.CTkOptionMenu(
            freq_row, variable=self.bk_intervalo,
            values=["Cada hora", "Cada 6 horas", "Cada 12 horas",
                    "Diario", "Cada semana"],
            width=180, height=36
        ).pack(side="left")

        ctk.CTkLabel(freq_row, text="  Hora específica (HH:MM):",
                     font=ctk.CTkFont(size=12), text_color="#94a3b8"
                     ).pack(side="left", padx=(16, 4))
        ctk.CTkEntry(freq_row, textvariable=self.bk_hora, width=80, height=36).pack(side="left")

        ctk.CTkButton(
            tab, text="✅ Programar Backup Automático", height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._programar_backup,
            fg_color="#065f46", hover_color="#047857"
        ).grid(row=6, column=0, padx=16, pady=(0, 16), sticky="w")

    # ── Tab Reporte ───────────────────────────────────────────────────────
    def _build_tab_reporte(self, tab):
        tab.grid_columnconfigure(0, weight=1)

        self.rpt_formato   = ctk.StringVar(value="PDF")
        self.rpt_intervalo = ctk.StringVar(value="Diario")
        self.rpt_hora      = ctk.StringVar(value="08:00")

        ctk.CTkLabel(tab, text="📄 Formato:", font=ctk.CTkFont(size=13),
                     text_color="#94a3b8").grid(row=0, column=0, padx=16, pady=(16, 6), sticky="w")

        fmt_row = ctk.CTkFrame(tab, fg_color="transparent")
        fmt_row.grid(row=1, column=0, padx=16, pady=(0, 8), sticky="ew")
        for fmt in ["TXT", "CSV", "PDF"]:
            ctk.CTkRadioButton(
                fmt_row, text=fmt, variable=self.rpt_formato, value=fmt,
                font=ctk.CTkFont(size=13)
            ).pack(side="left", padx=12)

        ctk.CTkLabel(tab, text="⏱ Frecuencia:", font=ctk.CTkFont(size=13),
                     text_color="#94a3b8").grid(row=2, column=0, padx=16, pady=(8, 4), sticky="w")

        freq_row = ctk.CTkFrame(tab, fg_color="transparent")
        freq_row.grid(row=3, column=0, padx=16, pady=(0, 12), sticky="ew")

        ctk.CTkOptionMenu(
            freq_row, variable=self.rpt_intervalo,
            values=["Cada hora", "Cada 6 horas", "Diario", "Cada semana"],
            width=180, height=36
        ).pack(side="left")

        ctk.CTkLabel(freq_row, text="  Hora (HH:MM):",
                     font=ctk.CTkFont(size=12), text_color="#94a3b8"
                     ).pack(side="left", padx=(16, 4))
        ctk.CTkEntry(freq_row, textvariable=self.rpt_hora, width=80, height=36).pack(side="left")

        ctk.CTkButton(
            tab, text="✅ Programar Reporte Automático", height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._programar_reporte,
            fg_color="#7c3aed", hover_color="#6d28d9"
        ).grid(row=4, column=0, padx=16, pady=(0, 16), sticky="w")

    # ── Tab Organizar ─────────────────────────────────────────────────────
    def _build_tab_organizar(self, tab):
        tab.grid_columnconfigure(0, weight=1)

        self.org_carpeta_var = ctk.StringVar()
        self.org_intervalo   = ctk.StringVar(value="Diario")
        self.org_hora        = ctk.StringVar(value="23:00")

        self._path_row(tab, "📂 Carpeta a organizar:", self.org_carpeta_var,
                       self._sel_org_carpeta, 0)

        ctk.CTkLabel(tab, text="⏱ Frecuencia:", font=ctk.CTkFont(size=13),
                     text_color="#94a3b8").grid(row=2, column=0, padx=16, pady=(8, 4), sticky="w")

        freq_row = ctk.CTkFrame(tab, fg_color="transparent")
        freq_row.grid(row=3, column=0, padx=16, pady=(0, 12), sticky="ew")

        ctk.CTkOptionMenu(
            freq_row, variable=self.org_intervalo,
            values=["Cada hora", "Cada 6 horas", "Diario", "Cada semana"],
            width=180, height=36
        ).pack(side="left")

        ctk.CTkLabel(freq_row, text="  Hora (HH:MM):",
                     font=ctk.CTkFont(size=12), text_color="#94a3b8"
                     ).pack(side="left", padx=(16, 4))
        ctk.CTkEntry(freq_row, textvariable=self.org_hora, width=80, height=36).pack(side="left")

        ctk.CTkButton(
            tab, text="✅ Programar Organización Automática", height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._programar_organizar,
            fg_color="#1e3a5f", hover_color="#2d5a8e"
        ).grid(row=4, column=0, padx=16, pady=(0, 16), sticky="w")

    # ── Tab Lista de tareas ───────────────────────────────────────────────
    def _build_tab_lista(self, tab):
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        top = ctk.CTkFrame(tab, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=8, pady=(12, 6))

        ctk.CTkLabel(top, text="Tareas programadas activas:",
                     font=ctk.CTkFont(size=13), text_color="#94a3b8"
                     ).pack(side="left")

        ctk.CTkButton(
            top, text="🗑 Cancelar todas", width=130, height=32,
            command=self._cancelar_todas,
            fg_color="#7f1d1d", hover_color="#991b1b"
        ).pack(side="right", padx=8)

        self.lista_text = ctk.CTkTextbox(
            tab, font=ctk.CTkFont(family="Consolas", size=12),
            fg_color="#0f172a", text_color="#e2e8f0", corner_radius=8
        )
        self.lista_text.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 12))
        self._actualizar_lista()

    # ── Log ───────────────────────────────────────────────────────────────
    def _build_log(self):
        frame = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=12, height=130)
        frame.grid(row=2, column=0, sticky="nsew", padx=16, pady=(4, 16))
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        ctk.CTkLabel(
            frame, text="📝 Registro de automatización",
            font=ctk.CTkFont(size=12, weight="bold"), text_color="#64748b"
        ).grid(row=0, column=0, padx=16, pady=(8, 4), sticky="w")

        self.log_box = ctk.CTkTextbox(
            frame, font=ctk.CTkFont(family="Consolas", size=11),
            fg_color="#0f172a", text_color="#94a3b8", corner_radius=6
        )
        self.log_box.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 10))

    # ── Helpers de UI ─────────────────────────────────────────────────────
    def _path_row(self, parent, label, var, cmd, row):
        ctk.CTkLabel(parent, text=label, font=ctk.CTkFont(size=13),
                     text_color="#94a3b8"
                     ).grid(row=row, column=0, padx=16, pady=(16, 4), sticky="w")
        r = ctk.CTkFrame(parent, fg_color="transparent")
        r.grid(row=row + 1, column=0, padx=16, pady=(0, 4), sticky="ew")
        r.grid_columnconfigure(0, weight=1)
        ctk.CTkEntry(r, textvariable=var, height=36).grid(row=0, column=0, sticky="ew", padx=(0, 8))
        ctk.CTkButton(r, text="Explorar", width=90, height=36, command=cmd,
                      fg_color="#1e3a5f", hover_color="#2d5a8e"
                      ).grid(row=0, column=1)

    def _sel_bk_origen(self):
        d = filedialog.askdirectory()
        if d:
            self.bk_origen_var.set(d)

    def _sel_bk_destino(self):
        d = filedialog.askdirectory()
        if d:
            self.bk_destino_var.set(d)

    def _sel_org_carpeta(self):
        d = filedialog.askdirectory()
        if d:
            self.org_carpeta_var.set(d)

    # ── Programación de tareas ────────────────────────────────────────────
    def _programar_backup(self):
        origen  = self.bk_origen_var.get().strip()
        destino = self.bk_destino_var.get().strip()
        if not origen or not destino:
            messagebox.showwarning("Aviso", "Especifica origen y destino del backup.")
            return

        def job():
            self._log(f"[AUTO] Backup ejecutado: {datetime.now().strftime('%H:%M:%S')}")
            if self._ref_backup:
                self._ref_backup.ejecutar_backup(origen, destino)

        self._registrar_job(job, self.bk_intervalo.get(), self.bk_hora.get(), "Backup Automático")

    def _programar_reporte(self):
        fmt = self.rpt_formato.get()

        def job():
            self._log(f"[AUTO] Reporte {fmt} ejecutado: {datetime.now().strftime('%H:%M:%S')}")
            if self._ref_reportes:
                self._ref_reportes.generar_reporte(fmt)

        self._registrar_job(job, self.rpt_intervalo.get(), self.rpt_hora.get(),
                            f"Reporte Automático ({fmt})")

    def _programar_organizar(self):
        carpeta = self.org_carpeta_var.get().strip()
        if not carpeta:
            messagebox.showwarning("Aviso", "Especifica la carpeta a organizar.")
            return

        def job():
            self._log(f"[AUTO] Organización ejecutada: {datetime.now().strftime('%H:%M:%S')}")
            if self._ref_organizador:
                self._ref_organizador.organizar_carpeta(carpeta)

        self._registrar_job(job, self.org_intervalo.get(), self.org_hora.get(),
                            f"Organización Automática")

    def _registrar_job(self, job, intervalo: str, hora: str, nombre: str):
        """Registra una tarea con schedule según el intervalo configurado."""
        try:
            if intervalo == "Cada hora":
                tag = f"auto_{len(self._tareas_activas)}"
                schedule.every().hour.do(job).tag(tag)
            elif intervalo == "Cada 6 horas":
                tag = f"auto_{len(self._tareas_activas)}"
                schedule.every(6).hours.do(job).tag(tag)
            elif intervalo == "Cada 12 horas":
                tag = f"auto_{len(self._tareas_activas)}"
                schedule.every(12).hours.do(job).tag(tag)
            elif intervalo == "Diario":
                tag = f"auto_{len(self._tareas_activas)}"
                schedule.every().day.at(hora).do(job).tag(tag)
            elif intervalo == "Cada semana":
                tag = f"auto_{len(self._tareas_activas)}"
                schedule.every().week.do(job).tag(tag)

            info = {
                "nombre":   nombre,
                "intervalo": intervalo,
                "hora":     hora,
                "tag":      tag,
                "creada":   datetime.now().strftime("%d/%m/%Y %H:%M"),
            }
            self._tareas_activas.append(info)

            self._log(f"✅ Programada: {nombre} — {intervalo} ({hora})")
            logger.info(f"Tarea programada: {nombre} [{intervalo}]")
            self._actualizar_lista()
            self._guardar_log(nombre, intervalo, hora)
            messagebox.showinfo("Tarea programada",
                                f"✅ '{nombre}' programada exitosamente.\n"
                                f"Frecuencia: {intervalo}")
        except Exception as e:
            logger.error(f"Error al programar tarea: {e}")
            messagebox.showerror("Error", f"No se pudo programar la tarea:\n{e}")

    def _cancelar_todas(self):
        if not self._tareas_activas:
            messagebox.showinfo("Info", "No hay tareas activas.")
            return
        if messagebox.askyesno("Confirmar", "¿Cancelar todas las tareas programadas?"):
            schedule.clear()
            self._tareas_activas.clear()
            self._log("🗑 Todas las tareas han sido canceladas.")
            self._actualizar_lista()

    def _actualizar_lista(self):
        self.lista_text.configure(state="normal")
        self.lista_text.delete("1.0", "end")
        if not self._tareas_activas:
            self.lista_text.insert("end", "No hay tareas programadas actualmente.\n")
        else:
            for i, t in enumerate(self._tareas_activas, 1):
                self.lista_text.insert(
                    "end",
                    f"[{i}] {t['nombre']}\n"
                    f"     Frecuencia: {t['intervalo']}  |  Hora: {t['hora']}\n"
                    f"     Creada: {t['creada']}\n\n"
                )
        self.lista_text.configure(state="disabled")

    # ── Log ───────────────────────────────────────────────────────────────
    def _log(self, msg: str):
        def _insert():
            self.log_box.configure(state="normal")
            ts = datetime.now().strftime("%H:%M:%S")
            self.log_box.insert("end", f"[{ts}] {msg}\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")
        self.after(0, _insert)

    def _guardar_log(self, nombre, intervalo, hora):
        os.makedirs("logs", exist_ok=True)
        with open(LOG_AUTO, "a", encoding="utf-8") as f:
            f.write(
                f"{datetime.now().strftime('%d/%m/%Y %H:%M:%S')} | "
                f"Tarea: {nombre} | Frecuencia: {intervalo} | Hora: {hora}\n"
            )