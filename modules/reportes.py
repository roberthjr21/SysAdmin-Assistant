"""
Módulo: reportes.py
Genera reportes del sistema en formato TXT, CSV y PDF.
"""

import customtkinter as ctk
import psutil
import platform
import socket
import os
import csv
import logging
import threading
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox

logger = logging.getLogger(__name__)

REPORTES_DIR = "reportes"


class ReportesFrame(ctk.CTkFrame):
    """Frame del módulo de generación de reportes."""

    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        os.makedirs(REPORTES_DIR, exist_ok=True)
        self._build_header()
        self._build_controls()
        self._build_preview()

    # ── Cabecera ──────────────────────────────────────────────────────────
    def _build_header(self):
        h = ctk.CTkFrame(self, fg_color="#16213e", height=64, corner_radius=0)
        h.grid(row=0, column=0, sticky="ew")
        h.grid_propagate(False)
        ctk.CTkLabel(
            h, text="📄  Generación de Reportes",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#4fc3f7"
        ).pack(side="left", padx=24, pady=16)

    # ── Panel de controles ────────────────────────────────────────────────
    def _build_controls(self):
        ctrl = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=12)
        ctrl.grid(row=1, column=0, sticky="ew", padx=16, pady=(12, 8))
        ctrl.grid_columnconfigure((0, 1, 2), weight=1)

        # Formato
        ctk.CTkLabel(ctrl, text="Formato de reporte:",
                     font=ctk.CTkFont(size=13), text_color="#94a3b8"
                     ).grid(row=0, column=0, padx=16, pady=(16, 6), sticky="w")

        self.formato_var = ctk.StringVar(value="TXT")
        for i, fmt in enumerate(["TXT", "CSV", "PDF"]):
            ctk.CTkRadioButton(
                ctrl, text=fmt, variable=self.formato_var, value=fmt,
                font=ctk.CTkFont(size=13)
            ).grid(row=1, column=i, padx=16, pady=(0, 12), sticky="w")

        # Secciones a incluir
        ctk.CTkLabel(ctrl, text="Incluir en el reporte:",
                     font=ctk.CTkFont(size=13), text_color="#94a3b8"
                     ).grid(row=2, column=0, columnspan=3, padx=16, pady=(8, 6), sticky="w")

        checks_frame = ctk.CTkFrame(ctrl, fg_color="transparent")
        checks_frame.grid(row=3, column=0, columnspan=3, padx=16, pady=(0, 12), sticky="ew")

        self.chk_sistema   = self._make_check(checks_frame, "Sistema OS",  0, True)
        self.chk_cpu       = self._make_check(checks_frame, "CPU",         1, True)
        self.chk_ram       = self._make_check(checks_frame, "RAM",         2, True)
        self.chk_disco     = self._make_check(checks_frame, "Disco",       3, True)
        self.chk_procesos  = self._make_check(checks_frame, "Procesos Top 10", 4, True)
        self.chk_red       = self._make_check(checks_frame, "Red",         5, True)

        # Botones
        btn_row = ctk.CTkFrame(ctrl, fg_color="transparent")
        btn_row.grid(row=4, column=0, columnspan=3, padx=16, pady=(0, 16), sticky="ew")

        ctk.CTkButton(
            btn_row, text="👁️  Vista Previa", height=40, width=140,
            command=self._vista_previa,
            fg_color="#1e3a5f", hover_color="#2d5a8e"
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_row, text="💾 Guardar Reporte", height=40, width=160,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._guardar_reporte,
            fg_color="#7c3aed", hover_color="#6d28d9"
        ).pack(side="left")

        self.status = ctk.CTkLabel(
            btn_row, text="", font=ctk.CTkFont(size=12), text_color="#4ade80"
        )
        self.status.pack(side="left", padx=16)

    def _make_check(self, parent, text, col, default=True):
        var = ctk.BooleanVar(value=default)
        ctk.CTkCheckBox(parent, text=text, variable=var,
                        font=ctk.CTkFont(size=12)).grid(
            row=0, column=col, padx=12, pady=4, sticky="w"
        )
        return var

    # ── Vista previa ──────────────────────────────────────────────────────
    def _build_preview(self):
        frame = ctk.CTkFrame(self, fg_color="#16213e", corner_radius=12)
        frame.grid(row=2, column=0, sticky="nsew", padx=16, pady=(4, 16))
        frame.grid_columnconfigure(0, weight=1)
        frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            frame, text="📋 Vista previa del reporte",
            font=ctk.CTkFont(size=13, weight="bold"), text_color="#4fc3f7"
        ).grid(row=0, column=0, padx=16, pady=(12, 6), sticky="w")

        self.preview_box = ctk.CTkTextbox(
            frame, font=ctk.CTkFont(family="Consolas", size=12),
            fg_color="#0f172a", text_color="#e2e8f0", corner_radius=8
        )
        self.preview_box.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

    # ── Recolección de datos ──────────────────────────────────────────────
    def _recolectar_datos(self) -> dict:
        """Recolecta toda la información del sistema en un diccionario."""
        datos = {"timestamp": datetime.now().strftime("%d/%m/%Y %H:%M:%S")}

        if self.chk_sistema.get():
            u = platform.uname()
            try:
                ip = socket.gethostbyname(socket.gethostname())
            except Exception:
                ip = "N/A"
            datos["sistema"] = {
                "Equipo":         u.node,
                "Sistema OS":     u.system,
                "Versión":        platform.version()[:60],
                "Arquitectura":   u.machine,
                "IP Local":       ip,
                "Usuario":        self._usuario(),
            }

        if self.chk_cpu.get():
            cpu = psutil.cpu_percent(interval=0.5)
            freq = psutil.cpu_freq()
            datos["cpu"] = {
                "Uso CPU":        f"{cpu:.1f}%",
                "Núcleos físicos": psutil.cpu_count(logical=False),
                "Núcleos lógicos": psutil.cpu_count(logical=True),
                "Frecuencia":     f"{freq.current:.0f} MHz" if freq else "N/A",
            }

        if self.chk_ram.get():
            m = psutil.virtual_memory()
            datos["ram"] = {
                "Total":     self._fmt(m.total),
                "Utilizada": self._fmt(m.used),
                "Libre":     self._fmt(m.available),
                "Uso %":     f"{m.percent:.1f}%",
            }

        if self.chk_disco.get():
            d = psutil.disk_usage("/")
            datos["disco"] = {
                "Total":     self._fmt(d.total),
                "Utilizado": self._fmt(d.used),
                "Libre":     self._fmt(d.free),
                "Uso %":     f"{d.percent:.1f}%",
            }

        if self.chk_red.get():
            net = psutil.net_io_counters()
            datos["red"] = {
                "Bytes enviados":   self._fmt(net.bytes_sent),
                "Bytes recibidos":  self._fmt(net.bytes_recv),
                "Paquetes enviados":   net.packets_sent,
                "Paquetes recibidos":  net.packets_recv,
            }

        if self.chk_procesos.get():
            procs = []
            for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_info"]):
                try:
                    procs.append({
                        "pid":  p.info["pid"],
                        "name": p.info["name"],
                        "cpu":  p.info["cpu_percent"] or 0.0,
                        "mem":  p.info["memory_info"].rss if p.info["memory_info"] else 0,
                    })
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            procs.sort(key=lambda x: x["cpu"], reverse=True)
            datos["procesos"] = procs[:10]

        return datos

    # ── Vista previa ──────────────────────────────────────────────────────
    def _vista_previa(self):
        threading.Thread(target=self._run_preview, daemon=True).start()

    def _run_preview(self):
        datos = self._recolectar_datos()
        texto = self._generar_txt(datos)
        self.after(0, lambda: self._mostrar_preview(texto))

    def _mostrar_preview(self, texto: str):
        self.preview_box.configure(state="normal")
        self.preview_box.delete("1.0", "end")
        self.preview_box.insert("end", texto)
        self.preview_box.configure(state="disabled")

    # ── Guardado ──────────────────────────────────────────────────────────
    def _guardar_reporte(self):
        threading.Thread(target=self._run_guardar, daemon=True).start()

    def _run_guardar(self):
        datos = self._recolectar_datos()
        fmt = self.formato_var.get()
        ts  = datetime.now().strftime("%Y%m%d_%H%M%S")
        nombre_base = f"reporte_{ts}"

        try:
            if fmt == "TXT":
                path = os.path.join(REPORTES_DIR, nombre_base + ".txt")
                self._guardar_txt(datos, path)
            elif fmt == "CSV":
                path = os.path.join(REPORTES_DIR, nombre_base + ".csv")
                self._guardar_csv(datos, path)
            elif fmt == "PDF":
                path = os.path.join(REPORTES_DIR, nombre_base + ".pdf")
                self._guardar_pdf(datos, path)

            logger.info(f"Reporte guardado: {path}")
            self.after(0, lambda: self.status.configure(text=f"✅ Guardado: {Path(path).name}"))
            self.after(0, lambda: messagebox.showinfo(
                "Reporte guardado", f"Reporte guardado en:\n{path}"
            ))
        except Exception as e:
            logger.error(f"Error al guardar reporte: {e}")
            self.after(0, lambda: messagebox.showerror("Error", f"Error al guardar:\n{e}"))

    # ── Generadores de formato ────────────────────────────────────────────
    def _generar_txt(self, datos: dict) -> str:
        lines = []
        sep = "=" * 60

        lines.append(sep)
        lines.append("    SYSADMIN ASSISTANT — REPORTE DEL SISTEMA")
        lines.append(f"    Fecha: {datos['timestamp']}")
        lines.append(sep)

        secciones = {
            "sistema":  ("💻 SISTEMA OPERATIVO",  None),
            "cpu":      ("⚡ CPU",                 None),
            "ram":      ("🧠 MEMORIA RAM",         None),
            "disco":    ("💾 DISCO DURO",           None),
            "red":      ("🌐 RED",                  None),
        }

        for clave, (titulo, _) in secciones.items():
            if clave in datos:
                lines.append(f"\n{titulo}")
                lines.append("-" * 40)
                for k, v in datos[clave].items():
                    lines.append(f"  {k:<22} {v}")

        if "procesos" in datos:
            lines.append("\n📊 TOP 10 PROCESOS POR USO DE CPU")
            lines.append("-" * 40)
            lines.append(f"  {'PID':<8} {'Nombre':<25} {'CPU%':<10} {'Memoria'}")
            for p in datos["procesos"]:
                lines.append(
                    f"  {p['pid']:<8} {p['name'][:24]:<25} "
                    f"{p['cpu']:<10.1f} {self._fmt(p['mem'])}"
                )

        lines.append(f"\n{sep}")
        lines.append("Generado por SYSADMIN ASSISTANT")
        return "\n".join(lines)

    def _guardar_txt(self, datos: dict, path: str):
        with open(path, "w", encoding="utf-8") as f:
            f.write(self._generar_txt(datos))

    def _guardar_csv(self, datos: dict, path: str):
        rows = []
        rows.append(["SYSADMIN ASSISTANT — Reporte", datos["timestamp"]])
        rows.append([])

        for clave in ["sistema", "cpu", "ram", "disco", "red"]:
            if clave in datos:
                rows.append([clave.upper()])
                rows.append(["Campo", "Valor"])
                for k, v in datos[clave].items():
                    rows.append([k, v])
                rows.append([])

        if "procesos" in datos:
            rows.append(["TOP PROCESOS"])
            rows.append(["PID", "Nombre", "CPU %", "Memoria"])
            for p in datos["procesos"]:
                rows.append([p["pid"], p["name"], f"{p['cpu']:.1f}", self._fmt(p["mem"])])

        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerows(rows)

    def _guardar_pdf(self, datos: dict, path: str):
        """Genera un PDF profesional usando ReportLab."""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.platypus import (
                SimpleDocTemplate, Paragraph, Spacer,
                Table, TableStyle, HRFlowable
            )
            from reportlab.lib.units import cm

            doc = SimpleDocTemplate(
                path, pagesize=A4,
                rightMargin=2*cm, leftMargin=2*cm,
                topMargin=2*cm, bottomMargin=2*cm
            )

            styles = getSampleStyleSheet()
            AZUL   = colors.HexColor("#1e3a8a")
            AZUL_C = colors.HexColor("#dbeafe")
            GRIS   = colors.HexColor("#f1f5f9")

            style_titulo = ParagraphStyle(
                "Titulo", parent=styles["Title"],
                fontSize=20, textColor=AZUL, spaceAfter=6
            )
            style_sub = ParagraphStyle(
                "Sub", parent=styles["Normal"],
                fontSize=10, textColor=colors.grey, spaceAfter=12
            )
            style_seccion = ParagraphStyle(
                "Seccion", parent=styles["Heading2"],
                fontSize=13, textColor=AZUL, spaceBefore=14, spaceAfter=6
            )
            style_normal = ParagraphStyle(
                "Normal2", parent=styles["Normal"],
                fontSize=10, spaceAfter=4
            )

            story = []

            # Portada
            story.append(Paragraph("⚙ SYSADMIN ASSISTANT", style_titulo))
            story.append(Paragraph("Reporte de Estado del Sistema", style_sub))
            story.append(Paragraph(f"Generado: {datos['timestamp']}", style_sub))
            story.append(HRFlowable(width="100%", thickness=2, color=AZUL))
            story.append(Spacer(1, 0.4*cm))

            def tabla_kv(d: dict, titulo: str):
                story.append(Paragraph(titulo, style_seccion))
                rows = [[k, str(v)] for k, v in d.items()]
                t = Table([[Paragraph(f"<b>{r[0]}</b>", style_normal),
                            Paragraph(r[1], style_normal)] for r in rows],
                          colWidths=[7*cm, 10*cm])
                t.setStyle(TableStyle([
                    ("BACKGROUND",  (0, 0), (-1, 0),  AZUL_C),
                    ("ROWBACKGROUNDS", (0, 0), (-1, -1), [GRIS, colors.white]),
                    ("GRID",        (0, 0), (-1, -1), 0.5, colors.lightgrey),
                    ("FONTSIZE",    (0, 0), (-1, -1), 10),
                    ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                    ("RIGHTPADDING",(0, 0), (-1, -1), 8),
                    ("TOPPADDING",  (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING",(0,0), (-1,-1),  5),
                ]))
                story.append(t)
                story.append(Spacer(1, 0.3*cm))

            for clave, titulo in [
                ("sistema", "💻 Sistema Operativo"),
                ("cpu",     "⚡ CPU"),
                ("ram",     "🧠 Memoria RAM"),
                ("disco",   "💾 Disco Duro"),
                ("red",     "🌐 Red"),
            ]:
                if clave in datos:
                    tabla_kv(datos[clave], titulo)

            # Tabla de procesos
            if "procesos" in datos:
                story.append(Paragraph("📊 Top 10 Procesos por CPU", style_seccion))
                cabecera = [
                    Paragraph("<b>PID</b>",     style_normal),
                    Paragraph("<b>Nombre</b>",  style_normal),
                    Paragraph("<b>CPU %</b>",   style_normal),
                    Paragraph("<b>Memoria</b>", style_normal),
                ]
                filas = [cabecera]
                for p in datos["procesos"]:
                    filas.append([
                        Paragraph(str(p["pid"]),       style_normal),
                        Paragraph(p["name"][:30],      style_normal),
                        Paragraph(f"{p['cpu']:.1f}%",  style_normal),
                        Paragraph(self._fmt(p["mem"]), style_normal),
                    ])
                t = Table(filas, colWidths=[2.5*cm, 8*cm, 3.5*cm, 3.5*cm])
                t.setStyle(TableStyle([
                    ("BACKGROUND",  (0, 0), (-1, 0),  AZUL),
                    ("TEXTCOLOR",   (0, 0), (-1, 0),  colors.white),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [GRIS, colors.white]),
                    ("GRID",        (0, 0), (-1, -1), 0.5, colors.lightgrey),
                    ("FONTSIZE",    (0, 0), (-1, -1), 10),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING",  (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING",(0,0), (-1,-1),  4),
                ]))
                story.append(t)

            story.append(Spacer(1, 0.5*cm))
            story.append(HRFlowable(width="100%", thickness=1, color=colors.lightgrey))
            story.append(Paragraph(
                "Generado automáticamente por SYSADMIN ASSISTANT",
                ParagraphStyle("footer", parent=styles["Normal"],
                               fontSize=8, textColor=colors.grey, alignment=1)
            ))

            doc.build(story)

        except ImportError:
            # Fallback si reportlab no está instalado
            self._guardar_txt(datos, path.replace(".pdf", "_fallback.txt"))
            raise RuntimeError(
                "ReportLab no instalado. Se generó un TXT alternativo.\n"
                "Instala con: pip install reportlab"
            )

    # ── Método público para automatización ───────────────────────────────
    def generar_reporte(self, formato: str = "TXT"):
        self.formato_var.set(formato)
        self._guardar_reporte()

    # ── Utilidades ────────────────────────────────────────────────────────
    @staticmethod
    def _usuario():
        try:
            import getpass
            return getpass.getuser()
        except Exception:
            return "N/A"

    @staticmethod
    def _fmt(n: int) -> str:
        for u in ("B", "KB", "MB", "GB"):
            if n < 1024:
                return f"{n:.1f} {u}"
            n //= 1024
        return f"{n:.1f} TB"
