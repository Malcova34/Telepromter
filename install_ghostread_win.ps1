# ============================================
#  GhostRead - Instalador Windows (PowerShell)
#  Ejecutar: click derecho > "Ejecutar con PowerShell"
#  O desde terminal: powershell -ExecutionPolicy Bypass -File install_ghostread_win.ps1
# ============================================

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "  ========================================" -ForegroundColor Cyan
Write-Host "      GhostRead - Instalador Windows" -ForegroundColor Cyan
Write-Host "      Teleprompter Invisible v1.0" -ForegroundColor Cyan
Write-Host "  ========================================" -ForegroundColor Cyan
Write-Host ""

# --- Detectar Documentos ---
$docs = [Environment]::GetFolderPath("MyDocuments")
$installDir = Join-Path $docs "teleprompter"

Write-Host "[1/5] Creando carpeta: $installDir" -ForegroundColor Yellow
New-Item -ItemType Directory -Path $installDir -Force | Out-Null
Write-Host "  OK" -ForegroundColor Green

# --- Verificar Python ---
Write-Host "[2/5] Verificando Python..." -ForegroundColor Yellow
try {
    $pyVer = & python --version 2>&1
    Write-Host "  OK - $pyVer" -ForegroundColor Green
} catch {
    Write-Host ""
    Write-Host "  ERROR: Python no esta instalado." -ForegroundColor Red
    Write-Host "  Descarga desde: https://www.python.org/downloads/" -ForegroundColor Red
    Write-Host "  IMPORTANTE: Marca 'Add Python to PATH' al instalar." -ForegroundColor Red
    Write-Host ""
    Read-Host "Presiona Enter para salir"
    exit 1
}

# --- Crear entorno virtual ---
Write-Host "[3/5] Creando entorno virtual..." -ForegroundColor Yellow
& python -m venv "$installDir\venv"
Write-Host "  OK" -ForegroundColor Green

# --- Escribir programa Python ---
Write-Host "[4/5] Instalando programa..." -ForegroundColor Yellow

$pythonCode = @'
"""
GhostRead Overlay - Teleprompter transparente (Windows)
Flota sobre cualquier ventana (PowerPoint, Zoom, Teams, etc.)
El texto aparece cerca de tu camara web.

Controles en overlay:
  Espacio=Play/Pausa  Up/Down=Velocidad  Left/Right=Mover texto
  R=Reiniciar  +/-=Tamano  O=Opacidad  Esc=Cerrar
  Arrastrar para mover la barra
"""
import tkinter as tk
from tkinter import scrolledtext, filedialog, font as tkfont
import json, os, platform

APP_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(APP_DIR, "ghostread_config.json")
DEFAULT_CFG = {
    "font_size": 26, "speed": 2.0, "opacity": 0.78,
    "text_color": "#00FF99", "bg_tint": "#0a0a14",
    "position": "top", "bar_height": 130, "last_text": ""
}

def load_cfg():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return {**DEFAULT_CFG, **json.load(f)}
        except:
            pass
    return dict(DEFAULT_CFG)

def save_cfg(c):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(c, f, ensure_ascii=False, indent=2)
    except:
        pass

def on_win():
    return platform.system() == "Windows"

def on_linux():
    return platform.system() == "Linux"

def get_font():
    return "Segoe UI" if on_win() else "Ubuntu"


class SetupWindow:
    def __init__(self):
        self.cfg = load_cfg()
        self.root = tk.Tk()
        self.root.title("GhostRead - Configurar Texto")
        self.root.configure(bg="#1a1a2e")
        self.root.geometry("660x720")
        self.root.minsize(500, 500)
        self.fn = get_font()
        self.fg = "#e0e0f0"
        self.bg = "#1a1a2e"
        self.bg2 = "#12121a"
        self.ac = "#6C63FF"
        self._build_ui()
        self.root.mainloop()

    def _build_ui(self):
        r = self.root
        fn = self.fn

        # Title
        tf = tk.Frame(r, bg=self.bg)
        tf.pack(fill="x", padx=30, pady=(24, 4))
        tk.Label(tf, text="GhostRead", font=(fn, 20, "bold"),
                 fg="#6C63FF", bg=self.bg).pack(anchor="w")
        tk.Label(tf, text="Teleprompter invisible - se pone encima de todo",
                 font=(fn, 10), fg="#8888aa", bg=self.bg).pack(anchor="w")

        # Text Area
        lf = tk.Frame(r, bg=self.bg)
        lf.pack(fill="x", padx=30, pady=(16, 4))
        tk.Label(lf, text="PEGA TU TEXTO AQUI", font=(fn, 9, "bold"),
                 fg="#8888aa", bg=self.bg).pack(anchor="w")

        self.ta = scrolledtext.ScrolledText(
            r, wrap="word", font=(fn, 12), bg=self.bg2, fg=self.fg,
            insertbackground=self.fg, relief="flat", bd=0, padx=14, pady=10,
            selectbackground=self.ac, selectforeground="#fff"
        )
        self.ta.pack(fill="both", expand=True, padx=30, pady=(0, 8))
        if self.cfg.get("last_text"):
            self.ta.insert("1.0", self.cfg["last_text"])

        # Load file
        bf = tk.Frame(r, bg=self.bg)
        bf.pack(fill="x", padx=30)
        tk.Button(bf, text="Cargar desde archivo .txt", font=(fn, 10),
                  bg="#222240", fg="#aaaacc", activebackground="#333355",
                  activeforeground="#fff", relief="flat", bd=0, padx=12, pady=6,
                  cursor="hand2", command=self._load_file).pack(anchor="w")

        # Settings
        sf = tk.Frame(r, bg=self.bg)
        sf.pack(fill="x", padx=30, pady=(12, 6))

        settings = [
            ("Tamano", "size", 14, 56, 1, self.cfg["font_size"]),
            ("Velocidad", "speed", 0.5, 8.0, 0.5, self.cfg["speed"]),
            ("Opacidad", "opacity", 0.3, 1.0, 0.05, self.cfg["opacity"]),
        ]
        for label, var_name, fr, to, res, default in settings:
            f = tk.Frame(sf, bg="#222240")
            f.pack(side="left", fill="x", expand=True, padx=2, ipady=6, ipadx=8)
            tk.Label(f, text=label, font=(fn, 10), fg="#8888aa", bg="#222240").pack(anchor="w", padx=8)
            if isinstance(default, float):
                v = tk.DoubleVar(value=default)
            else:
                v = tk.IntVar(value=default)
            setattr(self, f"{var_name}_var", v)
            tk.Scale(f, from_=fr, to=to, orient="horizontal", variable=v,
                     resolution=res, bg="#222240", fg=self.fg, troughcolor="#1a1a2e",
                     highlightthickness=0, sliderrelief="flat", bd=0,
                     activebackground=self.ac, length=140).pack(padx=8)

        # Position + Color
        r2 = tk.Frame(r, bg=self.bg)
        r2.pack(fill="x", padx=30, pady=(4, 6))
        tk.Label(r2, text="Posicion:", font=(fn, 10), fg="#8888aa",
                 bg=self.bg).pack(side="left", padx=(0, 6))
        self.pos_var = tk.StringVar(value=self.cfg["position"])
        for t, v in [("Arriba", "top"), ("Centro", "center"), ("Abajo", "bottom")]:
            tk.Radiobutton(r2, text=t, value=v, variable=self.pos_var,
                           font=(fn, 10), fg=self.fg, bg=self.bg,
                           selectcolor="#222240", activebackground=self.bg,
                           activeforeground="#fff", indicatoron=0, padx=10, pady=4,
                           relief="flat", bd=1, cursor="hand2").pack(side="left", padx=2)

        tk.Label(r2, text="   Color:", font=(fn, 10), fg="#8888aa",
                 bg=self.bg).pack(side="left", padx=(12, 6))
        self.color_var = tk.StringVar(value=self.cfg["text_color"])
        for cv in ["#00FF99", "#FFFFFF", "#00D9FF", "#FFD600"]:
            tk.Radiobutton(r2, text="  ", value=cv, variable=self.color_var,
                           bg=cv, selectcolor=cv, activebackground=cv,
                           indicatoron=0, width=2, height=1, relief="flat", bd=2,
                           cursor="hand2").pack(side="left", padx=2)

        # Height
        hf = tk.Frame(r, bg=self.bg)
        hf.pack(fill="x", padx=30, pady=(0, 6))
        tk.Label(hf, text="Altura barra (px):", font=(fn, 10), fg="#8888aa",
                 bg=self.bg).pack(side="left")
        self.height_var = tk.IntVar(value=self.cfg["bar_height"])
        tk.Scale(hf, from_=60, to=300, orient="horizontal", variable=self.height_var,
                 bg=self.bg, fg=self.fg, troughcolor="#1a1a2e", highlightthickness=0,
                 sliderrelief="flat", bd=0, activebackground=self.ac,
                 length=200).pack(side="left", padx=8)

        # Start button
        tk.Button(r, text="INICIAR OVERLAY", font=(fn, 14, "bold"),
                  bg=self.ac, fg="#ffffff", activebackground="#5a52e0",
                  activeforeground="#ffffff", relief="flat", bd=0, padx=20, pady=14,
                  cursor="hand2", command=self._start).pack(fill="x", padx=30, pady=(8, 16))

        tk.Label(r, text="Atajos: Espacio=Play/Pausa  Up/Down=Vel  Left/Right=Mover  R=Reiniciar  +/-=Tam  O=Opacidad  Esc=Cerrar",
                 font=(fn, 8), fg="#555570", bg=self.bg, wraplength=590).pack(pady=(0, 10))

    def _load_file(self):
        p = filedialog.askopenfilename(filetypes=[("Texto", "*.txt"), ("Todos", "*.*")])
        if p:
            try:
                with open(p, "r", encoding="utf-8") as f:
                    c = f.read()
                self.ta.delete("1.0", "end")
                self.ta.insert("1.0", c)
            except:
                pass

    def _start(self):
        t = self.ta.get("1.0", "end").strip()
        if not t:
            self.ta.focus_set()
            return
        self.cfg.update({
            "font_size": self.size_var.get(),
            "speed": self.speed_var.get(),
            "opacity": self.opacity_var.get(),
            "text_color": self.color_var.get(),
            "position": self.pos_var.get(),
            "bar_height": self.height_var.get(),
            "last_text": t,
        })
        save_cfg(self.cfg)
        self.root.destroy()
        OverlayWindow(t, self.cfg)


class OverlayWindow:
    def __init__(self, text, cfg):
        self.text = text
        self.cfg = cfg
        self.playing = False
        self.scroll_y = 0.0
        self.speed = cfg["speed"]
        self.fsize = cfg["font_size"]
        self.opacity = cfg["opacity"]
        self.op_levels = [0.3, 0.45, 0.6, 0.78, 0.9, 1.0]
        self.op_idx = min(range(len(self.op_levels)),
                         key=lambda i: abs(self.op_levels[i] - self.opacity))
        self.dragging = False
        self.dx = 0
        self.dy = 0

        self.root = tk.Tk()
        self.root.title("GhostRead")
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        bh = cfg["bar_height"]

        positions = {"top": 0, "center": (sh - bh) // 2, "bottom": sh - bh - 60}
        y = positions.get(cfg["position"], 0)

        self.root.geometry(f"{sw}x{bh}+0+{y}")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", self.opacity)

        bg = cfg.get("bg_tint", "#0a0a14")
        if on_win():
            self.root.attributes("-transparentcolor", "#000000")
            self.root.configure(bg="#000000")
            bg = "#0a0a14"
        else:
            self.root.configure(bg=bg)
        self.bgtint = bg

        self._build()
        self._keys()
        self._tick()
        self.root.mainloop()

    def _build(self):
        bh = self.cfg["bar_height"]
        sw = self.root.winfo_screenwidth()
        fn = get_font()

        self.cv = tk.Canvas(self.root, bg=self.bgtint, highlightthickness=0, cursor="fleur")
        self.cv.pack(fill="both", expand=True)

        self.tfont = tkfont.Font(family=fn, size=self.fsize)
        self.titem = self.cv.create_text(
            sw // 2, bh // 2, text=self.text, font=self.tfont,
            fill=self.cfg["text_color"], width=sw - 100, anchor="n", justify="center"
        )
        self.stxt = self.cv.create_text(
            12, bh - 16,
            text="PAUSA | Espacio=Play  Up/Down=Vel  Left/Right=Mover  Esc=Cerrar",
            font=(fn, 8), fill="#556677", anchor="w"
        )
        self.itxt = self.cv.create_text(
            sw - 12, bh - 16,
            text=f"Vel:{self.speed:.1f} Tam:{self.fsize}px",
            font=(fn, 8), fill="#556677", anchor="e"
        )
        self.pbar = self.cv.create_rectangle(0, 0, 0, 2, fill="#6C63FF", outline="")

        self.cv.bind("<ButtonPress-1>", self._ds)
        self.cv.bind("<B1-Motion>", self._dm)
        self.cv.bind("<ButtonRelease-1>", self._de)

    def _keys(self):
        b = self.root.bind
        b("<space>", lambda e: self._pp())
        b("<Up>", lambda e: self._cs(0.5))
        b("<Down>", lambda e: self._cs(-0.5))
        b("<Left>", lambda e: self._ms(-25))
        b("<Right>", lambda e: self._ms(25))
        b("<plus>", lambda e: self._cf(2))
        b("<equal>", lambda e: self._cf(2))
        b("<minus>", lambda e: self._cf(-2))
        b("r", lambda e: self._rst())
        b("R", lambda e: self._rst())
        b("o", lambda e: self._co())
        b("O", lambda e: self._co())
        b("<Escape>", lambda e: self._close())
        b("<Control-q>", lambda e: self._close())

    def _pp(self):
        self.playing = not self.playing
        s = "PLAY" if self.playing else "PAUSA"
        self.cv.itemconfig(self.stxt, text=f"{s} | Espacio=Toggle  Up/Down=Vel  Esc=Cerrar")

    def _cs(self, d):
        self.speed = max(0.5, min(10, self.speed + d))
        self._ui()

    def _cf(self, d):
        self.fsize = max(12, min(60, self.fsize + d))
        self.tfont.configure(size=self.fsize)
        self._ui()

    def _ms(self, px):
        self.scroll_y = max(0, self.scroll_y + px)
        self._apply()

    def _rst(self):
        self.scroll_y = 0
        self.playing = False
        self._apply()
        self.cv.itemconfig(self.stxt, text="REINICIADO | Espacio=Play  Esc=Cerrar")
        self.cv.coords(self.pbar, 0, 0, 0, 2)

    def _co(self):
        self.op_idx = (self.op_idx + 1) % len(self.op_levels)
        self.opacity = self.op_levels[self.op_idx]
        self.root.attributes("-alpha", self.opacity)
        pct = int(self.opacity * 100)
        self.cv.itemconfig(self.stxt, text=f"Opacidad:{pct}% | O=Cambiar  Esc=Cerrar")

    def _ui(self):
        self.cv.itemconfig(self.itxt, text=f"Vel:{self.speed:.1f} Tam:{self.fsize}px")

    def _apply(self):
        bh = self.cfg["bar_height"]
        self.cv.coords(self.titem, self.root.winfo_width() // 2, bh // 2 - self.scroll_y)
        bb = self.cv.bbox(self.titem)
        if bb:
            tt = bb[3] - bb[1]
            if tt > 0:
                p = min(max(0, self.scroll_y / max(1, tt - bh)), 1.0)
                self.cv.coords(self.pbar, 0, 0, int(self.root.winfo_width() * p), 2)

    def _tick(self):
        if self.playing:
            self.scroll_y += self.speed
            self._apply()
        self.root.after(33, self._tick)

    def _ds(self, e):
        self.dragging = True
        self.dx = e.x_root - self.root.winfo_x()
        self.dy = e.y_root - self.root.winfo_y()

    def _dm(self, e):
        if self.dragging:
            self.root.geometry(f"+{e.x_root - self.dx}+{e.y_root - self.dy}")

    def _de(self, e):
        self.dragging = False

    def _close(self):
        self.cfg.update({"font_size": self.fsize, "speed": self.speed, "opacity": self.opacity})
        save_cfg(self.cfg)
        self.root.destroy()
        SetupWindow()


if __name__ == "__main__":
    SetupWindow()
'@

# Escribir el archivo Python
$appPath = Join-Path $installDir "ghostread_app.py"
[System.IO.File]::WriteAllText($appPath, $pythonCode, [System.Text.Encoding]::UTF8)
Write-Host "  OK - ghostread_app.py" -ForegroundColor Green

# --- Crear lanzador .bat ---
$launcherContent = @"
@echo off
cd /d "$installDir"
call venv\Scripts\activate.bat
python ghostread_app.py
"@
$launcherPath = Join-Path $installDir "GhostRead.bat"
[System.IO.File]::WriteAllText($launcherPath, $launcherContent, [System.Text.Encoding]::UTF8)
Write-Host "  OK - GhostRead.bat" -ForegroundColor Green

# --- Acceso directo en escritorio ---
Write-Host "[5/5] Creando acceso directo en escritorio..." -ForegroundColor Yellow
try {
    $WshShell = New-Object -ComObject WScript.Shell
    $desktopPath = [Environment]::GetFolderPath("Desktop")
    $shortcut = $WshShell.CreateShortcut("$desktopPath\GhostRead.lnk")
    $shortcut.TargetPath = $launcherPath
    $shortcut.WorkingDirectory = $installDir
    $shortcut.Description = "Teleprompter Invisible - GhostRead"
    $shortcut.Save()
    Write-Host "  OK" -ForegroundColor Green
} catch {
    Write-Host "  No se pudo crear acceso directo (no es critico)" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "  ========================================" -ForegroundColor Green
Write-Host "    GhostRead instalado correctamente!" -ForegroundColor Green
Write-Host "  ========================================" -ForegroundColor Green
Write-Host ""
Write-Host "  Carpeta: $installDir" -ForegroundColor White
Write-Host "  Ejecutar: doble clic en GhostRead.bat" -ForegroundColor White
Write-Host "  o en el acceso directo del escritorio" -ForegroundColor White
Write-Host ""

$answer = Read-Host "Ejecutar GhostRead ahora? (s/n)"
if ($answer -eq "s" -or $answer -eq "S") {
    Set-Location $installDir
    & "$installDir\venv\Scripts\python.exe" "$installDir\ghostread_app.py"
}
