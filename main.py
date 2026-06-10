"""
SYSADMIN ASSISTANT - Herramienta Profesional de Administración de Sistemas
Punto de entrada principal de la aplicación.
"""

import customtkinter as ctk
from modules.sistema import SistemaFrame
from modules.procesos import ProcesosFrame
from modules.organizador import OrganizadorFrame
from modules.backup import BackupFrame
from modules.reportes import ReportesFrame
from modules.automatizacion import AutomatizacionFrame
import threading
import schedule
import time
import logging
import os
from datetime import datetime

# ─── Configuración de logging global ───────────────────────────────────────────
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(f"logs/sysadmin_{datetime.now().strftime('%Y%m%d')}.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def run_scheduler():
    """Hilo en segundo plano que ejecuta tareas programadas con schedule."""
    while True:
        schedule.run_pending()
        time.sleep(1)


class SysAdminApp(ctk.CTk):
    """Ventana principal de SYSADMIN ASSISTANT con navegación lateral."""

    def __init__(self):
        super().__init__()

        # ── Configuración de la ventana ─────────────────────────────────────
        self.title("SYSADMIN ASSISTANT")
        self.geometry("1280x780")
        self.minsize(1100, 680)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self._build_ui()
        self._show_frame("sistema")
        self._start_scheduler()

        logger.info("SYSADMIN ASSISTANT iniciado correctamente.")

    # ── Construcción de la interfaz ─────────────────────────────────────────
    def _build_ui(self):
        """Construye la barra lateral y el área de contenido principal."""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ── Panel lateral ───────────────────────────────────────────────────
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#1a1a2e")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_rowconfigure(10, weight=1)

        # Logo / título
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.grid(row=0, column=0, padx=16, pady=(24, 8), sticky="ew")

        ctk.CTkLabel(
            logo_frame,
            text="⚙",
            font=ctk.CTkFont(size=36, weight="bold"),
            text_color="#4fc3f7"
        ).pack()
        ctk.CTkLabel(
            logo_frame,
            text="SYSADMIN",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ffffff"
        ).pack()
        ctk.CTkLabel(
            logo_frame,
            text="ASSISTANT",
            font=ctk.CTkFont(size=11),
            text_color="#90caf9"
        ).pack()

        ctk.CTkFrame(self.sidebar, height=1, fg_color="#2d2d4e").grid(
            row=1, column=0, padx=16, pady=8, sticky="ew"
        )

        # ── Botones de navegación ───────────────────────────────────────────
        nav_items = [
            ("🖥️  Sistema",          "sistema"),
            ("📊  Procesos",          "procesos"),
            ("📁  Organizador",       "organizador"),
            ("💾  Backups",           "backup"),
            ("📄  Reportes",          "reportes"),
            ("⏰  Automatización",    "automatizacion"),
        ]

        self.nav_buttons = {}
        for i, (label, key) in enumerate(nav_items):
            btn = ctk.CTkButton(
                self.sidebar,
                text=label,
                anchor="w",
                height=44,
                corner_radius=8,
                font=ctk.CTkFont(size=13),
                fg_color="transparent",
                hover_color="#2d2d5e",
                text_color="#cbd5e1",
                command=lambda k=key: self._show_frame(k)
            )
            btn.grid(row=i + 2, column=0, padx=12, pady=3, sticky="ew")
            self.nav_buttons[key] = btn

        # ── Pie del panel lateral ───────────────────────────────────────────
        self.status_label = ctk.CTkLabel(
            self.sidebar,
            text="● En línea",
            font=ctk.CTkFont(size=11),
            text_color="#4ade80"
        )
        self.status_label.grid(row=11, column=0, padx=16, pady=16, sticky="sw")

        # ── Área de contenido ───────────────────────────────────────────────
        self.content_area = ctk.CTkFrame(self, corner_radius=0, fg_color="#0f0f23")
        self.content_area.grid(row=0, column=1, sticky="nsew")
        self.content_area.grid_columnconfigure(0, weight=1)
        self.content_area.grid_rowconfigure(0, weight=1)

        # ── Instancias de cada módulo ───────────────────────────────────────
        self.frames = {
            "sistema":       SistemaFrame(self.content_area),
            "procesos":      ProcesosFrame(self.content_area),
            "organizador":   OrganizadorFrame(self.content_area),
            "backup":        BackupFrame(self.content_area),
            "reportes":      ReportesFrame(self.content_area),
            "automatizacion": AutomatizacionFrame(self.content_area),
        }

        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky="nsew")

    # ── Navegación ──────────────────────────────────────────────────────────
    def _show_frame(self, key: str):
        """Muestra el frame solicitado y resalta el botón activo."""
        self.frames[key].tkraise()
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color="#1e3a5f", text_color="#ffffff")
            else:
                btn.configure(fg_color="transparent", text_color="#cbd5e1")
        logger.debug(f"Módulo activo: {key}")

    # ── Scheduler ──────────────────────────────────────────────────────────
    def _start_scheduler(self):
        """Inicia el hilo daemon para tareas automáticas con schedule."""
        t = threading.Thread(target=run_scheduler, daemon=True)
        t.start()


# ── Punto de entrada ────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = SysAdminApp()
    app.mainloop()
