"""
Módulo: procesos.py
Monitor de procesos en tiempo real: lista, búsqueda y terminación.
"""

import customtkinter as ctk
import psutil
import threading
import logging
from tkinter import messagebox

logger = logging.getLogger(__name__)


class ProcesosFrame(ctk.CTkFrame):
    """Frame del monitor de procesos del sistema."""

    COLUMNS = [
        ("PID",       80),
        ("Nombre",    220),
        ("CPU %",     90),
        ("Memoria",   110),
        ("Estado",    100),
    ]

    def __init__(self, parent):
        super().__init__(parent, corner_radius=0, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._procesos: list[dict] = []
        self._seleccionado: dict | None = None

        self._build_header()
        self._build_toolbar()
        self._build_table()
        self._build_footer()
        self.actualizar()

    # ── Cabecera ─────────────────────────────────────────────────────────
    def _build_header(self):
        h = ctk.CTkFrame(self, fg_color="#16213e", height=64, corner_radius=0)
        h.grid(row=0, column=0, sticky="ew")
        h.grid_propagate(False)
        ctk.CTkLabel(
            h, text="📊  Monitor de Procesos",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color="#4fc3f7"
        ).pack(side="left", padx=24, pady=16)

    # ── Barra de herramientas ─────────────────────────────────────────────
    def _build_toolbar(self):
        tb = ctk.CTkFrame(self, fg_color="#0d1b2e", height=52, corner_radius=0)
        tb.grid(row=1, column=0, sticky="ew")
        tb.grid_propagate(False)

        self.search_var = ctk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._filtrar())

        ctk.CTkLabel(tb, text="🔍", font=ctk.CTkFont(size=16)).pack(side="left", padx=(16, 4), pady=12)
        ctk.CTkEntry(
            tb, textvariable=self.search_var,
            placeholder_text="Buscar proceso...",
            width=240, height=34
        ).pack(side="left", pady=12)

        ctk.CTkButton(
            tb, text="🔄 Actualizar", width=120, height=34,
            command=self.actualizar,
            fg_color="#1e3a5f", hover_color="#2d5a8e"
        ).pack(side="left", padx=12, pady=12)

        ctk.CTkButton(
            tb, text="⛔ Finalizar proceso", width=150, height=34,
            command=self._finalizar_proceso,
            fg_color="#7f1d1d", hover_color="#991b1b"
        ).pack(side="left", pady=12)

        self.total_label = ctk.CTkLabel(
            tb, text="", font=ctk.CTkFont(size=12), text_color="#64748b"
        )
        self.total_label.pack(side="right", padx=20)

    # ── Tabla de procesos ─────────────────────────────────────────────────
    def _build_table(self):
        container = ctk.CTkFrame(self, fg_color="#111827", corner_radius=0)
        container.grid(row=2, column=0, sticky="nsew", padx=0, pady=0)
        container.grid_columnconfigure(0, weight=1)
        container.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Encabezados
        header_row = ctk.CTkFrame(container, fg_color="#1e293b", height=36, corner_radius=0)
        header_row.grid(row=0, column=0, sticky="ew")
        for i, (col, w) in enumerate(self.COLUMNS):
            ctk.CTkLabel(
                header_row, text=col, width=w,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#94a3b8", anchor="w"
            ).grid(row=0, column=i, padx=(12 if i == 0 else 4, 4), pady=6, sticky="w")

        # Área scrollable de filas
        self.scroll_area = ctk.CTkScrollableFrame(
            container, fg_color="transparent", corner_radius=0
        )
        self.scroll_area.grid(row=1, column=0, sticky="nsew")
        self.scroll_area.grid_columnconfigure(0, weight=1)

        self.rows_frame = self.scroll_area

    # ── Pie ───────────────────────────────────────────────────────────────
    def _build_footer(self):
        foot = ctk.CTkFrame(self, fg_color="#0d1b2e", height=32, corner_radius=0)
        foot.grid(row=3, column=0, sticky="ew")
        foot.grid_propagate(False)
        self.info_label = ctk.CTkLabel(
            foot, text="Haz clic en un proceso para seleccionarlo",
            font=ctk.CTkFont(size=11), text_color="#475569"
        )
        self.info_label.pack(side="left", padx=16, pady=6)

    # ── Lógica de datos ───────────────────────────────────────────────────
    def actualizar(self):
        """Recarga la lista de procesos en un hilo secundario."""
        threading.Thread(target=self._cargar_procesos, daemon=True).start()

    def _cargar_procesos(self):
        procs = []
        for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_info", "status"]):
            try:
                info = p.info
                procs.append({
                    "pid":    info["pid"],
                    "nombre": info["name"] or "?",
                    "cpu":    info["cpu_percent"] or 0.0,
                    "mem":    info["memory_info"].rss if info["memory_info"] else 0,
                    "estado": info["status"] or "?",
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass

        procs.sort(key=lambda x: x["cpu"], reverse=True)
        self._procesos = procs
        self.after(0, self._filtrar)

    def _filtrar(self):
        """Filtra y renderiza filas según el texto de búsqueda."""
        query = self.search_var.get().lower()
        filtrados = [
            p for p in self._procesos
            if query in p["nombre"].lower() or query in str(p["pid"])
        ] if query else self._procesos

        for w in self.rows_frame.winfo_children():
            w.destroy()
        self._seleccionado = None

        for i, proc in enumerate(filtrados[:500]):   # límite de 500 filas por rendimiento
            self._render_row(proc, i)

        self.total_label.configure(text=f"{len(filtrados)} procesos")

    def _render_row(self, proc: dict, idx: int):
        color_bg = "#161b27" if idx % 2 == 0 else "#1a2030"
        row = ctk.CTkFrame(self.rows_frame, fg_color=color_bg, corner_radius=4, height=32)
        row.grid(row=idx, column=0, sticky="ew", padx=4, pady=1)
        row.grid_propagate(False)

        cpu_color = (
            "#ef4444" if proc["cpu"] > 50
            else "#f59e0b" if proc["cpu"] > 20
            else "#cbd5e1"
        )
        values = [
            (str(proc["pid"]),                self.COLUMNS[0][1], "#94a3b8"),
            (proc["nombre"][:28],             self.COLUMNS[1][1], "#e2e8f0"),
            (f"{proc['cpu']:.1f}%",           self.COLUMNS[2][1], cpu_color),
            (self._fmt_mem(proc["mem"]),       self.COLUMNS[3][1], "#93c5fd"),
            (proc["estado"],                  self.COLUMNS[4][1], "#6ee7b7"),
        ]

        for j, (txt, w, color) in enumerate(values):
            lbl = ctk.CTkLabel(
                row, text=txt, width=w,
                font=ctk.CTkFont(size=12), text_color=color, anchor="w"
            )
            lbl.grid(row=0, column=j, padx=(12 if j == 0 else 4, 4), pady=4, sticky="w")
            lbl.bind("<Button-1>", lambda e, p=proc, r=row: self._seleccionar(p, r))

        row.bind("<Button-1>", lambda e, p=proc, r=row: self._seleccionar(p, r))

    def _seleccionar(self, proc: dict, row_frame):
        """Resalta la fila seleccionada."""
        # Quitar resaltado previo
        if self._seleccionado and self._seleccionado.get("_frame"):
            try:
                self._seleccionado["_frame"].configure(fg_color=self._seleccionado["_orig"])
            except Exception:
                pass

        orig = row_frame.cget("fg_color")
        row_frame.configure(fg_color="#1e3a5f")
        proc["_frame"] = row_frame
        proc["_orig"]  = orig
        self._seleccionado = proc
        self.info_label.configure(
            text=f"Seleccionado: [{proc['pid']}] {proc['nombre']}  |  CPU: {proc['cpu']:.1f}%  |  Mem: {self._fmt_mem(proc['mem'])}"
        )

    def _finalizar_proceso(self):
        """Termina el proceso seleccionado con confirmación."""
        if not self._seleccionado:
            messagebox.showwarning("Aviso", "Selecciona un proceso primero.")
            return
        proc = self._seleccionado
        confirm = messagebox.askyesno(
            "Confirmar",
            f"¿Terminar proceso '{proc['nombre']}' (PID {proc['pid']})?",
        )
        if not confirm:
            return
        try:
            p = psutil.Process(proc["pid"])
            p.terminate()
            p.wait(timeout=3)
            logger.info(f"Proceso terminado: {proc['nombre']} (PID {proc['pid']})")
            messagebox.showinfo("Éxito", f"Proceso '{proc['nombre']}' finalizado.")
            self._seleccionado = None
            self.actualizar()
        except psutil.NoSuchProcess:
            messagebox.showinfo("Info", "El proceso ya no existe.")
            self.actualizar()
        except psutil.AccessDenied:
            messagebox.showerror("Error", "Permiso denegado para finalizar este proceso.")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            logger.error(f"Error al finalizar proceso: {e}")

    @staticmethod
    def _fmt_mem(n):
        for unit in ("B", "KB", "MB", "GB"):
            if n < 1024:
                return f"{n:.1f} {unit}"
            n /= 1024
        return f"{n:.1f} TB"
