# ⚙ SYSADMIN ASSISTANT

> Herramienta profesional de administración de sistemas operativos con interfaz gráfica moderna.

---

## 📋 Descripción

**SYSADMIN ASSISTANT** es una aplicación de escritorio desarrollada en Python que permite a administradores de sistemas y usuarios avanzados monitorear, administrar y automatizar tareas del sistema operativo desde una interfaz gráfica moderna con tema oscuro.

---

## 🚀 Instalación

### Requisitos previos
- Python 3.10 o superior
- pip actualizado

### Pasos

```bash
# 1. Clona o descarga el proyecto
cd SYSADMIN_ASSISTANT

# 2. (Recomendado) Crea un entorno virtual
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/macOS

# 3. Instala las dependencias
pip install -r requirements.txt

# 4. Ejecuta la aplicación
python main.py
```

---

## 🗂️ Estructura del Proyecto

```
SYSADMIN_ASSISTANT/
│
├── main.py                  # Punto de entrada y ventana principal
│
├── modules/
│   ├── __init__.py
│   ├── sistema.py           # Módulo: información del sistema
│   ├── procesos.py          # Módulo: monitor de procesos
│   ├── organizador.py       # Módulo: organizador de archivos
│   ├── backup.py            # Módulo: copias de seguridad
│   ├── reportes.py          # Módulo: generación de reportes
│   └── automatizacion.py    # Módulo: tareas programadas
│
├── reportes/                # Carpeta de reportes generados
├── backups/                 # Carpeta sugerida para backups
├── logs/                    # Logs del sistema y actividades
├── assets/                  # Recursos visuales (íconos, etc.)
│
├── requirements.txt
└── README.md
```

---

## 📦 Módulos

### 🖥️ 1. Sistema (`sistema.py`)
Muestra información en tiempo real del equipo:
- Nombre del equipo, usuario, sistema operativo, arquitectura
- IP local y estadísticas de red
- Uso de CPU con barra de progreso y código de color
- Estado de la RAM (total, usada, libre)
- Estado del disco (total, usado, libre)
- Tiempo de encendido del sistema (uptime)

Se actualiza automáticamente cada 3 segundos en un hilo secundario.

---

### 📊 2. Procesos (`procesos.py`)
Monitor de procesos del sistema operativo:
- Tabla con PID, nombre, % CPU, uso de memoria y estado
- Búsqueda en tiempo real por nombre o PID
- Resaltado del proceso seleccionado
- Botón para **finalizar proceso** con confirmación de seguridad
- Ordena por mayor uso de CPU

---

### 📁 3. Organizador (`organizador.py`)
Clasifica automáticamente archivos de una carpeta por extensión:

| Categoría     | Extensiones                            |
|---------------|----------------------------------------|
| Documentos    | PDF, DOCX, XLSX, PPTX, TXT, CSV       |
| Imágenes      | JPG, PNG, GIF, BMP, SVG, WEBP         |
| Videos        | MP4, AVI, MKV, MOV, WMV               |
| Audio         | MP3, WAV, FLAC, AAC                   |
| Código        | PY, JS, HTML, CSS, JAVA, CPP, C       |
| Comprimidos   | ZIP, RAR, 7Z, TAR, GZ                 |
| Ejecutables   | EXE, MSI                              |
| Otros         | Cualquier extensión no reconocida      |

Incluye vista previa antes de organizar y evita sobreescribir archivos duplicados.

---

### 💾 4. Backup (`backup.py`)
Sistema completo de copias de seguridad:
- Selección de carpeta origen y destino
- Copia recursiva preservando estructura de directorios
- Barra de progreso en tiempo real
- Panel de estadísticas: archivos copiados, tamaño total, duración
- Historial persistente guardado en `logs/backup_historial.log`

---

### 📄 5. Reportes (`reportes.py`)
Genera reportes del sistema en tres formatos:

- **TXT**: Reporte de texto plano organizado con separadores
- **CSV**: Reporte tabular compatible con Excel
- **PDF**: Reporte profesional con tablas, colores y diseño corporativo (requiere `reportlab`)

Secciones configurables: Sistema OS, CPU, RAM, Disco, Red, Top 10 Procesos.

Los reportes se guardan automáticamente en la carpeta `reportes/` con marca de tiempo.

---

### ⏰ 6. Automatización (`automatizacion.py`)
Programa tareas que se ejecutan en segundo plano usando `schedule`:

| Tarea                | Frecuencias disponibles                        |
|----------------------|------------------------------------------------|
| Backup automático    | Cada hora / 6h / 12h / Diario / Semanal       |
| Reporte automático   | Cada hora / 6h / Diario / Semanal              |
| Organización auto.   | Cada hora / 6h / Diario / Semanal              |

- Permite especificar hora exacta para tareas diarias
- Lista de tareas activas con opción de cancelar todas
- Registro de tareas en `logs/automatizacion.log`

---

## 🎨 Características de la Interfaz

| Característica           | Descripción                                        |
|--------------------------|----------------------------------------------------|
| Tema oscuro              | Paleta azul oscura profesional                    |
| Barra de progreso        | En operaciones de backup y organización           |
| Código de colores        | Verde/amarillo/rojo según nivel de uso de recursos|
| Actualización automática | Sistema se actualiza cada 3 segundos              |
| Logs en tiempo real      | Todas las operaciones quedan registradas          |
| Navegación lateral       | Panel sidebar con íconos y botones activos        |

---

## 🛠️ Tecnologías Utilizadas

| Librería         | Uso                                     |
|------------------|-----------------------------------------|
| `customtkinter`  | Interfaz gráfica moderna con tema oscuro|
| `psutil`         | Monitoreo de sistema, procesos y red    |
| `schedule`       | Programación de tareas automáticas      |
| `reportlab`      | Generación de reportes PDF              |
| `shutil`         | Operaciones de copia de archivos        |
| `pathlib`        | Manejo moderno de rutas                 |
| `threading`      | Operaciones en segundo plano            |
| `logging`        | Sistema de logs                         |
| `csv`            | Exportación en formato CSV              |

---

## 📝 Logs del Sistema

| Archivo                         | Contenido                        |
|---------------------------------|----------------------------------|
| `logs/sysadmin_YYYYMMDD.log`    | Log general de la aplicación     |
| `logs/backup_historial.log`     | Historial de backups realizados  |
| `logs/automatizacion.log`       | Registro de tareas programadas   |

---

## ⚠️ Notas

- En Windows, algunas operaciones sobre procesos del sistema requieren ejecutar como **Administrador**.
- El módulo de PDF requiere `reportlab`. Si no está instalado, el sistema genera un TXT alternativo automáticamente.
- La actualización automática del monitor de sistema usa hilos daemon para no bloquear la interfaz.

---

## 👨‍💻 Autor

Desarrollado con Python 3 como proyecto académico de Ingeniería de Sistemas.

---

*SYSADMIN ASSISTANT — Administración de sistemas simplificada.*
