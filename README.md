# 👻 GhostRead — Teleprompter Invisible

Teleprompter transparente que flota sobre cualquier ventana (PowerPoint, Zoom, Teams, LibreOffice, etc.)  
El texto aparece cerca de tu cámara web para que parezca que estás mirando directamente al lente.

## 🚀 Instalación

### Linux / Ubuntu
```bash
chmod +x install_ghostread.sh
./install_ghostread.sh
```

### Windows
Click derecho en `install_ghostread_win.ps1` → **"Ejecutar con PowerShell"**

O desde terminal:
```powershell
powershell -ExecutionPolicy Bypass -File install_ghostread_win.ps1
```

Ambos instaladores:
- Crean la carpeta `Documentos/teleprompter/`
- Crean un entorno virtual de Python
- Instalan el programa
- Crean un acceso directo en el escritorio

## 🎮 Controles en el Overlay

| Tecla | Acción |
|-------|--------|
| `Espacio` | ▶ Play / ⏸ Pausa |
| `↑ / ↓` | Aumentar / reducir velocidad |
| `← / →` | Mover texto manualmente |
| `R` | Reiniciar al inicio |
| `+ / -` | Aumentar / reducir tamaño de texto |
| `O` | Cambiar opacidad |
| `Esc` | Cerrar overlay |
| `Arrastrar` | Mover la barra a donde quieras |

## 📋 Requisitos

- Python 3.8+
- tkinter (incluido en Python en Windows, se instala automáticamente en Ubuntu)

## 📁 Estructura

```
teleprompter/
├── install_ghostread.sh        # Instalador Linux/Ubuntu
├── install_ghostread_win.ps1   # Instalador Windows
├── ghostread_app.py            # App principal (cross-platform)
└── README.md
```
