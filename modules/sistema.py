"""
Módulo: sistema.py
Muestra información completa del sistema operativo, hardware y red.
"""

import customtkinter as ctk
import psutil
import platform
import socket
import threading
import time
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class SistemaFrame(ctk.CTkFrame):
    """Frame principal del módulo de información del sistema."""

    REFRESH_INTERVAL = 5  # segundos (aumentado para evitar problemas de concurrencia)

    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_content()
        self._start_auto_refresh()

    # ── Cabecera ─────────────────────────────────────────────────────────────
    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="#16213e", height=64, corner_radius=0)
        header.grid(row=0, column=0, sticky="ew")
        header.grid_propagate(False)

        ctk.CTkLabel(
            header,
            text="🖥️  Información del Sistema",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#4fc3f7"
        ).pack(side="left", padx=24, pady=16)

        self.last_update = ctk.CTkLabel(
            header,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="#64748b"
        )
        self.last_update.pack(side="right", padx=24)

        ctk.CTkButton(
            header,
            text="🔄 Actualizar",
            width=120,
            height=34,
            command=self._refresh,
            fg_color="#1e3a5f",
            hover_color="#2d5a8e"
        ).pack(side="right", padx=8, pady=14)

    # ── Contenido principal ───────────────────────────────────────────────
    def _build_content(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.grid(row=1, column=0, sticky="nsew", padx=16, pady=16)
        scroll.grid_columnconfigure((0, 1), weight=1)

        # ── Tarjetas ─────────────────────────────────────────────────────
        self.card_sistema   = self._make_card(scroll, "💻 Sistema Operativo", 0, 0)
        self.card_red       = self._make_card(scroll, "🌐 Red",               0, 1)
        self.card_cpu       = self._make_card(scroll, "⚡ CPU",               1, 0)
        self.card_ram       = self._make_card(scroll, "🧠 Memoria RAM",       1, 1)
        self.card_disco     = self._make_card(scroll, "💾 Disco Duro",        2, 0)
        self.card_uptime    = self._make_card(scroll, "⏱️ Uptime",            2, 1)

    def _make_card(self, parent, title, row, col):
        """Crea y devuelve una tarjeta de información."""
        frame = ctk.CTkFrame(parent, fg_color="#16213e", corner_radius=12)
        frame.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")
        frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            frame,
            text=title,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#4fc3f7"
        ).grid(row=0, column=0, padx=16, pady=(14, 6), sticky="w")

        ctk.CTkFrame(frame, height=1, fg_color="#2d2d4e").grid(
            row=1, column=0, sticky="ew", padx=12
        )

        content = ctk.CTkFrame(frame, fg_color="transparent")
        content.grid(row=2, column=0, sticky="ew", padx=6, pady=10)
        content.grid_columnconfigure(1, weight=1)

        return content

    def _add_row(self, parent, label, value, row, color="#e2e8f0"):
        """Agrega una fila clave-valor en una tarjeta."""
        ctk.CTkLabel(
            parent,
            text=label,
            font=ctk.CTkFont(size=12),
            text_color="#94a3b8",
            anchor="w"
        ).grid(row=row, column=0, padx=10, pady=2, sticky="w")

        ctk.CTkLabel(
            parent,
            text=value,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=color,
            anchor="w",
            wraplength=240
        ).grid(row=row, column=1, padx=10, pady=2, sticky="w")

    def _add_progress(self, parent, label, value, row, color="#4fc3f7"):
        """Agrega una fila con barra de progreso."""
        ctk.CTkLabel(
            parent,
            text=label,
            font=ctk.CTkFont(size=12),
            text_color="#94a3b8"
        ).grid(row=row, column=0, padx=10, pady=(4, 0), sticky="w")

        ctk.CTkLabel(
            parent,
            text=f"{value:.1f}%",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=color
        ).grid(row=row, column=1, padx=10, pady=(4, 0), sticky="e")

        bar = ctk.CTkProgressBar(parent, height=8, corner_radius=4, progress_color=color)
        bar.grid(row=row + 1, column=0, columnspan=2, padx=10, pady=(2, 6), sticky="ew")
        bar.set(value / 100)
        return bar

    # ── Recolección y visualización de datos ─────────────────────────────
    def _refresh(self):
        """Inicia la actualización asincrónica en un hilo secundario."""
        threading.Thread(target=self._refresh_async, daemon=True).start()

    def _refresh_async(self):
        """Ejecuta la actualización en un hilo secundario y programa updates en el principal."""
        try:
            # Recolectar datos del sistema
            sistema_data = self._collect_sistema()
            red_data = self._collect_red()
            cpu_data = self._collect_cpu()
            ram_data = self._collect_ram()
            disco_data = self._collect_disco()
            uptime_data = self._collect_uptime()
            
            # Actualizar UI en el hilo principal usando after()
            self.after(0, lambda: self._update_ui_sistema(sistema_data))
            self.after(0, lambda: self._update_ui_red(red_data))
            self.after(0, lambda: self._update_ui_cpu(cpu_data))
            self.after(0, lambda: self._update_ui_ram(ram_data))
            self.after(0, lambda: self._update_ui_disco(disco_data))
            self.after(0, lambda: self._update_ui_uptime(uptime_data))
            
            ts = datetime.now().strftime("%H:%M:%S")
            self.after(0, lambda: self.last_update.configure(text=f"Última actualización: {ts}"))
        except Exception as e:
            logger.error(f"Error al actualizar sistema: {e}")

    def _clear_card(self, card):
        """Limpia los widgets de una tarjeta de forma segura."""
        try:
            for w in list(card.winfo_children()):
                w.destroy()
        except Exception:
            pass

    # ── Recolectores de datos (se ejecutan en hilo secundario) ──────────────
    def _collect_sistema(self):
        try:
            uname = platform.uname()
            return {
                "node": uname.node,
                "user": self._get_user(),
                "system": uname.system,
                "version": platform.version()[:40],
                "machine": uname.machine,
                "processor": uname.processor[:30] if uname.processor else "N/A",
            }
        except Exception as e:
            logger.warning(f"Error recolectando datos de sistema: {e}")
            return {}

    def _collect_red(self):
        try:
            hostname = socket.gethostname()
            ip = socket.gethostbyname(hostname)
        except Exception:
            hostname = "N/A"
            ip = "No disponible"
        
        try:
            net = psutil.net_io_counters()
            sent = self._fmt_bytes(net.bytes_sent)
            recv = self._fmt_bytes(net.bytes_recv)
        except Exception:
            sent = recv = "N/A"

        return {
            "hostname": hostname,
            "ip": ip,
            "sent": sent,
            "recv": recv,
        }

    def _collect_cpu(self):
        try:
            uso = psutil.cpu_percent(interval=0.5)
            freq = psutil.cpu_freq()
            color = "#ef4444" if uso > 85 else "#f59e0b" if uso > 60 else "#4ade80"
            return {
                "phys": str(psutil.cpu_count(logical=False)),
                "logi": str(psutil.cpu_count(logical=True)),
                "freq": f"{freq.current:.0f} MHz / {freq.max:.0f} MHz max" if freq else "N/A",
                "uso": uso,
                "color": color,
                "tiene_freq": freq is not None,
            }
        except Exception as e:
            logger.warning(f"Error recolectando datos de CPU: {e}")
            return {}

    def _collect_ram(self):
        try:
            mem = psutil.virtual_memory()
            color = "#ef4444" if mem.percent > 85 else "#f59e0b" if mem.percent > 65 else "#4ade80"
            return {
                "total": self._fmt_bytes(mem.total),
                "used": self._fmt_bytes(mem.used),
                "free": self._fmt_bytes(mem.available),
                "percent": mem.percent,
                "color": color,
            }
        except Exception as e:
            logger.warning(f"Error recolectando datos de RAM: {e}")
            return {}

    def _collect_disco(self):
        try:
            disco = psutil.disk_usage("/")
            color = "#ef4444" if disco.percent > 90 else "#f59e0b" if disco.percent > 75 else "#4ade80"
            return {
                "total": self._fmt_bytes(disco.total),
                "used": self._fmt_bytes(disco.used),
                "free": self._fmt_bytes(disco.free),
                "percent": disco.percent,
                "color": color,
            }
        except Exception as e:
            logger.warning(f"Error recolectando datos de disco: {e}")
            return {}

    def _collect_uptime(self):
        try:
            boot = datetime.fromtimestamp(psutil.boot_time())
            delta = datetime.now() - boot
            horas, rem = divmod(int(delta.total_seconds()), 3600)
            mins, segs = divmod(rem, 60)
            return {
                "boot": boot.strftime("%d/%m/%Y %H:%M"),
                "uptime": f"{horas}h {mins}m {segs}s",
                "fecha": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                "procs": str(len(list(psutil.process_iter()))),
            }
        except Exception as e:
            logger.warning(f"Error recolectando datos de uptime: {e}")
            return {}

    # ── Actualizadores de UI (se ejecutan en el hilo principal) ──────────────
    def _update_ui_sistema(self, data):
        try:
            if not data:
                return
            self._clear_card(self.card_sistema)
            self._add_row(self.card_sistema, "Equipo:", data.get("node", "N/A"), 0)
            self._add_row(self.card_sistema, "Usuario:", data.get("user", "N/A"), 1)
            self._add_row(self.card_sistema, "S.O.:", data.get("system", "N/A"), 2)
            self._add_row(self.card_sistema, "Versión:", data.get("version", "N/A"), 3)
            self._add_row(self.card_sistema, "Arquitectura:", data.get("machine", "N/A"), 4)
            self._add_row(self.card_sistema, "Procesador:", data.get("processor", "N/A"), 5)
        except Exception as e:
            logger.warning(f"Error actualizando UI de sistema: {e}")

    def _update_ui_red(self, data):
        try:
            if not data:
                return
            self._clear_card(self.card_red)
            self._add_row(self.card_red, "Hostname:", data.get("hostname", "N/A"), 0)
            self._add_row(self.card_red, "IP Local:", data.get("ip", "N/A"), 1, "#4ade80")
            self._add_row(self.card_red, "Enviado:", data.get("sent", "N/A"), 2)
            self._add_row(self.card_red, "Recibido:", data.get("recv", "N/A"), 3)
        except Exception as e:
            logger.warning(f"Error actualizando UI de red: {e}")

    def _update_ui_cpu(self, data):
        try:
            if not data:
                return
            self._clear_card(self.card_cpu)
            self._add_row(self.card_cpu, "Núcleos físicos:", data.get("phys", "N/A"), 0)
            self._add_row(self.card_cpu, "Núcleos lógicos:", data.get("logi", "N/A"), 1)
            if data.get("tiene_freq"):
                self._add_row(self.card_cpu, "Frecuencia:", data.get("freq", "N/A"), 2)
                self._add_progress(self.card_cpu, "Uso CPU:", data.get("uso", 0), 3, data.get("color", "#4fc3f7"))
            else:
                self._add_progress(self.card_cpu, "Uso CPU:", data.get("uso", 0), 2, data.get("color", "#4fc3f7"))
        except Exception as e:
            logger.warning(f"Error actualizando UI de CPU: {e}")

    def _update_ui_ram(self, data):
        try:
            if not data:
                return
            self._clear_card(self.card_ram)
            self._add_row(self.card_ram, "Total:", data.get("total", "N/A"), 0)
            self._add_row(self.card_ram, "Utilizada:", data.get("used", "N/A"), 1, "#f59e0b")
            self._add_row(self.card_ram, "Libre:", data.get("free", "N/A"), 2, "#4ade80")
            self._add_progress(self.card_ram, "Uso RAM:", data.get("percent", 0), 3, data.get("color", "#4fc3f7"))
        except Exception as e:
            logger.warning(f"Error actualizando UI de RAM: {e}")

    def _update_ui_disco(self, data):
        try:
            if not data:
                return
            self._clear_card(self.card_disco)
            self._add_row(self.card_disco, "Total:", data.get("total", "N/A"), 0)
            self._add_row(self.card_disco, "Utilizado:", data.get("used", "N/A"), 1, "#f59e0b")
            self._add_row(self.card_disco, "Libre:", data.get("free", "N/A"), 2, "#4ade80")
            self._add_progress(self.card_disco, "Uso Disco:", data.get("percent", 0), 3, data.get("color", "#4fc3f7"))
        except Exception as e:
            logger.warning(f"Error actualizando UI de disco: {e}")

    def _update_ui_uptime(self, data):
        try:
            if not data:
                return
            self._clear_card(self.card_uptime)
            self._add_row(self.card_uptime, "Inicio del sistema:", data.get("boot", "N/A"), 0)
            self._add_row(self.card_uptime, "Tiempo encendido:", data.get("uptime", "N/A"), 1, "#4fc3f7")
            self._add_row(self.card_uptime, "Fecha/Hora actual:", data.get("fecha", "N/A"), 2)
            self._add_row(self.card_uptime, "Procesos activos:", data.get("procs", "N/A"), 3)
        except Exception as e:
            logger.warning(f"Error actualizando UI de uptime: {e}")

    # ── Utilidades ────────────────────────────────────────────────────────
    @staticmethod
    def _fmt_bytes(n):
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if n < 1024:
                return f"{n:.2f} {unit}"
            n /= 1024
        return f"{n:.2f} PB"

    @staticmethod
    def _get_user():
        try:
            import getpass
            return getpass.getuser()
        except Exception:
            return "Desconocido"

    # ── Auto-refresh ──────────────────────────────────────────────────────
    def _start_auto_refresh(self):
        self._refresh()
        self._schedule_next()

    def _schedule_next(self):
        self.after(self.REFRESH_INTERVAL * 1000, self._auto_tick)

    def _auto_tick(self):
        self._refresh()
        self._schedule_next()
