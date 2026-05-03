"""
GhostRead Overlay — Teleprompter transparente (Versión Linux/Ubuntu)
Flota sobre cualquier ventana (PowerPoint, LibreOffice, Zoom, etc.)
El texto aparece cerca de tu cámara web para que parezca que miras al lente.

Controles:
  - Espacio: Play / Pausa
  - Flechas ↑↓: Más rápido / más lento
  - Flechas ←→: Retroceder / avanzar texto manualmente
  - R: Reiniciar al inicio
  - +/-: Aumentar / reducir tamaño de texto
  - O: Cambiar opacidad (cicla entre niveles)
  - Ctrl+Q o Escape: Cerrar
  - Arrastrar: Mover la barra a donde quieras
"""

import tkinter as tk
from tkinter import scrolledtext, filedialog, font as tkfont
import json
import os
import sys
import platform
import subprocess

# ===== PATHS =====
APP_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(APP_DIR, "ghostread_config.json")

DEFAULT_CONFIG = {
    "font_size": 26,
    "speed": 2.0,
    "opacity": 0.78,
    "text_color": "#00FF99",
    "bg_tint": "#0a0a14",
    "position": "top",
    "bar_height": 130,
    "last_text": "",
}


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
                return {**DEFAULT_CONFIG, **saved}
        except Exception:
            pass
    return dict(DEFAULT_CONFIG)


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def is_linux():
    return platform.system() == "Linux"


def is_windows():
    return platform.system() == "Windows"


# =============================================
#   SETUP WINDOW
# =============================================
class SetupWindow:
    def __init__(self):
        self.cfg = load_config()
        self.root = tk.Tk()
        self.root.title("👻 GhostRead — Configurar Texto")
        self.root.configure(bg="#1a1a2e")
        self.root.geometry("660x720")
        self.root.minsize(500, 500)

        # Try to set icon
        try:
            icon_path = os.path.join(APP_DIR, "icon.png")
            if os.path.exists(icon_path):
                img = tk.PhotoImage(file=icon_path)
                self.root.iconphoto(True, img)
        except Exception:
            pass

        self.font_ui = ("Ubuntu", 11) if is_linux() else ("Segoe UI", 11)
        self.font_title = ("Ubuntu", 20, "bold") if is_linux() else ("Segoe UI", 20, "bold")
        self.font_sub = ("Ubuntu", 10) if is_linux() else ("Segoe UI", 10)
        self.font_small = ("Ubuntu", 8) if is_linux() else ("Segoe UI", 8)
        self.fg = "#e0e0f0"
        self.bg = "#1a1a2e"
        self.bg2 = "#12121a"
        self.accent = "#6C63FF"

        self._build_ui()
        self.root.mainloop()

    def _build_ui(self):
        r = self.root

        # ---- Title ----
        title_frame = tk.Frame(r, bg=self.bg)
        title_frame.pack(fill="x", padx=30, pady=(24, 4))
        tk.Label(title_frame, text="👻 GhostRead", font=self.font_title,
                 fg="#6C63FF", bg=self.bg).pack(anchor="w")
        tk.Label(title_frame, text="Teleprompter invisible — se pone encima de todo",
                 font=self.font_sub, fg="#8888aa", bg=self.bg).pack(anchor="w")

        # ---- Text Area ----
        lbl_frame = tk.Frame(r, bg=self.bg)
        lbl_frame.pack(fill="x", padx=30, pady=(16, 4))
        tk.Label(lbl_frame, text="PEGA TU TEXTO AQUÍ", font=(self.font_sub[0], 9, "bold"),
                 fg="#8888aa", bg=self.bg).pack(anchor="w")

        self.text_area = scrolledtext.ScrolledText(
            r, wrap="word", font=(self.font_ui[0], 12),
            bg=self.bg2, fg=self.fg, insertbackground=self.fg,
            relief="flat", bd=0, padx=14, pady=10,
            selectbackground=self.accent, selectforeground="#fff"
        )
        self.text_area.pack(fill="both", expand=True, padx=30, pady=(0, 8))

        if self.cfg.get("last_text"):
            self.text_area.insert("1.0", self.cfg["last_text"])

        # ---- Load file button ----
        file_btn_frame = tk.Frame(r, bg=self.bg)
        file_btn_frame.pack(fill="x", padx=30)
        load_btn = tk.Button(
            file_btn_frame, text="📂 Cargar desde archivo .txt",
            font=self.font_sub, bg="#222240", fg="#aaaacc",
            activebackground="#333355", activeforeground="#fff",
            relief="flat", bd=0, padx=12, pady=6, cursor="hand2",
            command=self._load_file
        )
        load_btn.pack(anchor="w")

        # ---- Settings Row ----
        settings_frame = tk.Frame(r, bg=self.bg)
        settings_frame.pack(fill="x", padx=30, pady=(12, 6))

        # Font size
        sf1 = tk.Frame(settings_frame, bg="#222240")
        sf1.pack(side="left", fill="x", expand=True, padx=(0, 4), ipady=6, ipadx=8)
        tk.Label(sf1, text="🔤 Tamaño", font=self.font_sub, fg="#8888aa", bg="#222240").pack(anchor="w", padx=8)
        self.size_var = tk.IntVar(value=self.cfg["font_size"])
        tk.Scale(sf1, from_=14, to=56, orient="horizontal", variable=self.size_var,
                 bg="#222240", fg=self.fg, troughcolor="#1a1a2e",
                 highlightthickness=0, sliderrelief="flat", bd=0,
                 activebackground=self.accent, length=140).pack(padx=8)

        # Speed
        sf2 = tk.Frame(settings_frame, bg="#222240")
        sf2.pack(side="left", fill="x", expand=True, padx=(4, 4), ipady=6, ipadx=8)
        tk.Label(sf2, text="⚡ Velocidad", font=self.font_sub, fg="#8888aa", bg="#222240").pack(anchor="w", padx=8)
        self.speed_var = tk.DoubleVar(value=self.cfg["speed"])
        tk.Scale(sf2, from_=0.5, to=8.0, orient="horizontal", variable=self.speed_var,
                 resolution=0.5, bg="#222240", fg=self.fg, troughcolor="#1a1a2e",
                 highlightthickness=0, sliderrelief="flat", bd=0,
                 activebackground=self.accent, length=140).pack(padx=8)

        # Opacity
        sf3 = tk.Frame(settings_frame, bg="#222240")
        sf3.pack(side="left", fill="x", expand=True, padx=(4, 0), ipady=6, ipadx=8)
        tk.Label(sf3, text="👻 Opacidad", font=self.font_sub, fg="#8888aa", bg="#222240").pack(anchor="w", padx=8)
        self.opacity_var = tk.DoubleVar(value=self.cfg["opacity"])
        tk.Scale(sf3, from_=0.3, to=1.0, orient="horizontal", variable=self.opacity_var,
                 resolution=0.05, bg="#222240", fg=self.fg, troughcolor="#1a1a2e",
                 highlightthickness=0, sliderrelief="flat", bd=0,
                 activebackground=self.accent, length=140).pack(padx=8)

        # ---- Position + Color + Height ----
        row2 = tk.Frame(r, bg=self.bg)
        row2.pack(fill="x", padx=30, pady=(4, 6))

        tk.Label(row2, text="Posición:", font=self.font_sub, fg="#8888aa", bg=self.bg).pack(side="left", padx=(0, 6))
        self.pos_var = tk.StringVar(value=self.cfg["position"])
        for pos_text, pos_val in [("🔝 Arriba", "top"), ("🔘 Centro", "center"), ("🔽 Abajo", "bottom")]:
            tk.Radiobutton(
                row2, text=pos_text, value=pos_val, variable=self.pos_var,
                font=self.font_sub, fg=self.fg, bg=self.bg,
                selectcolor="#222240", activebackground=self.bg, activeforeground="#fff",
                indicatoron=0, padx=10, pady=4, relief="flat", bd=1, cursor="hand2"
            ).pack(side="left", padx=2)

        tk.Label(row2, text="   Color:", font=self.font_sub, fg="#8888aa", bg=self.bg).pack(side="left", padx=(12, 6))
        self.color_var = tk.StringVar(value=self.cfg["text_color"])
        for c_val, _ in [("#00FF99", "Verde"), ("#FFFFFF", "Blanco"), ("#00D9FF", "Cyan"), ("#FFD600", "Amarillo")]:
            tk.Radiobutton(
                row2, text="  ", value=c_val, variable=self.color_var,
                bg=c_val, selectcolor=c_val, activebackground=c_val,
                indicatoron=0, width=2, height=1, relief="flat", bd=2, cursor="hand2"
            ).pack(side="left", padx=2)

        # Height
        height_frame = tk.Frame(r, bg=self.bg)
        height_frame.pack(fill="x", padx=30, pady=(0, 6))
        tk.Label(height_frame, text="Altura de la barra (px):", font=self.font_sub, fg="#8888aa", bg=self.bg).pack(side="left")
        self.height_var = tk.IntVar(value=self.cfg["bar_height"])
        tk.Scale(height_frame, from_=60, to=300, orient="horizontal", variable=self.height_var,
                 bg=self.bg, fg=self.fg, troughcolor="#1a1a2e",
                 highlightthickness=0, sliderrelief="flat", bd=0,
                 activebackground=self.accent, length=200).pack(side="left", padx=8)

        # ---- START ----
        start_btn = tk.Button(
            r, text="🚀  INICIAR OVERLAY", font=(self.font_ui[0], 14, "bold"),
            bg=self.accent, fg="#ffffff",
            activebackground="#5a52e0", activeforeground="#ffffff",
            relief="flat", bd=0, padx=20, pady=14, cursor="hand2",
            command=self._start_overlay
        )
        start_btn.pack(fill="x", padx=30, pady=(8, 16))

        # Shortcuts info
        tk.Label(
            r,
            text="Atajos en overlay: Espacio=Play/Pausa  ↑↓=Velocidad  ←→=Mover  R=Reiniciar  +/-=Tamaño  O=Opacidad  Esc=Cerrar",
            font=self.font_small, fg="#555570", bg=self.bg, wraplength=590
        ).pack(pady=(0, 10))

    def _load_file(self):
        path = filedialog.askopenfilename(
            title="Seleccionar archivo de texto",
            filetypes=[("Texto", "*.txt"), ("Todos", "*.*")]
        )
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    content = f.read()
                self.text_area.delete("1.0", "end")
                self.text_area.insert("1.0", content)
            except Exception as e:
                print(f"Error leyendo archivo: {e}")

    def _start_overlay(self):
        text = self.text_area.get("1.0", "end").strip()
        if not text:
            self.text_area.focus_set()
            return

        self.cfg["font_size"] = self.size_var.get()
        self.cfg["speed"] = self.speed_var.get()
        self.cfg["opacity"] = self.opacity_var.get()
        self.cfg["text_color"] = self.color_var.get()
        self.cfg["position"] = self.pos_var.get()
        self.cfg["bar_height"] = self.height_var.get()
        self.cfg["last_text"] = text
        save_config(self.cfg)

        self.root.destroy()
        OverlayWindow(text, self.cfg)


# =============================================
#   OVERLAY WINDOW — Always on top
# =============================================
class OverlayWindow:
    def __init__(self, text, cfg):
        self.text = text
        self.cfg = cfg
        self.is_playing = False
        self.scroll_offset = 0.0
        self.speed = cfg["speed"]
        self.font_size = cfg["font_size"]
        self.opacity = cfg["opacity"]
        self.opacity_levels = [0.3, 0.45, 0.6, 0.78, 0.9, 1.0]
        self.opacity_idx = self._closest_opacity_idx(self.opacity)
        self.dragging = False
        self.drag_start_x = 0
        self.drag_start_y = 0

        self.root = tk.Tk()
        self.root.title("GhostRead Overlay")

        # ---- Window geometry ----
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        bar_h = cfg["bar_height"]

        if cfg["position"] == "top":
            x, y = 0, 0
        elif cfg["position"] == "center":
            x, y = 0, (screen_h - bar_h) // 2
        else:
            x, y = 0, screen_h - bar_h - 60

        self.root.geometry(f"{screen_w}x{bar_h}+{x}+{y}")
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", self.opacity)

        # Background color for the bar
        bg_tint = cfg.get("bg_tint", "#0a0a14")
        self.root.configure(bg=bg_tint)

        # On Windows, make black pixels transparent
        if is_windows():
            self.root.attributes("-transparentcolor", "#000000")
            self.root.configure(bg="#000000")
            bg_tint = "#0a0a14"

        self.bg_tint = bg_tint

        self._build_overlay()
        self._bind_keys()
        self._animate()
        self.root.mainloop()

    def _closest_opacity_idx(self, val):
        diffs = [abs(v - val) for v in self.opacity_levels]
        return diffs.index(min(diffs))

    def _build_overlay(self):
        bar_h = self.cfg["bar_height"]
        screen_w = self.root.winfo_screenwidth()

        self.canvas = tk.Canvas(
            self.root, bg=self.bg_tint, highlightthickness=0, cursor="fleur"
        )
        self.canvas.pack(fill="both", expand=True)

        # Gradient-like top/bottom edges
        for i in range(8):
            alpha_hex = format(max(5, 20 - i * 3), '02x')
            edge_color = f"#{alpha_hex}{alpha_hex}{alpha_hex}"
            self.canvas.create_rectangle(0, i, screen_w, i + 1, fill=edge_color, outline="")
            self.canvas.create_rectangle(0, bar_h - i - 1, screen_w, bar_h - i, fill=edge_color, outline="")

        # Font selection for Linux
        if is_linux():
            font_family = "Ubuntu"
        else:
            font_family = "Segoe UI"

        self.text_font = tkfont.Font(family=font_family, size=self.font_size, weight="normal")

        # Main text
        self.text_item = self.canvas.create_text(
            screen_w // 2, bar_h // 2,
            text=self.text,
            font=self.text_font,
            fill=self.cfg["text_color"],
            width=screen_w - 100,
            anchor="n",
            justify="center"
        )

        # Status bar
        status_font = (font_family, 8)
        self.status_text = self.canvas.create_text(
            12, bar_h - 16,
            text="⏸ PAUSA  |  Espacio=▶  ↑↓=Vel  ←→=Mover  R=Reiniciar  Esc=Cerrar",
            font=status_font, fill="#556677", anchor="w"
        )

        self.speed_text = self.canvas.create_text(
            screen_w - 12, bar_h - 16,
            text=f"Vel: {self.speed:.1f}  |  Tamaño: {self.font_size}px",
            font=status_font, fill="#556677", anchor="e"
        )

        # Thin progress line at the very top
        self.progress_line = self.canvas.create_rectangle(
            0, 0, 0, 2, fill="#6C63FF", outline=""
        )

        # Drag events
        self.canvas.bind("<ButtonPress-1>", self._on_drag_start)
        self.canvas.bind("<B1-Motion>", self._on_drag_motion)
        self.canvas.bind("<ButtonRelease-1>", self._on_drag_end)

    def _bind_keys(self):
        self.root.bind("<space>", lambda e: self._toggle_play())
        self.root.bind("<Up>", lambda e: self._change_speed(0.5))
        self.root.bind("<Down>", lambda e: self._change_speed(-0.5))
        self.root.bind("<Left>", lambda e: self._manual_scroll(-25))
        self.root.bind("<Right>", lambda e: self._manual_scroll(25))
        self.root.bind("<plus>", lambda e: self._change_font_size(2))
        self.root.bind("<equal>", lambda e: self._change_font_size(2))
        self.root.bind("<minus>", lambda e: self._change_font_size(-2))
        self.root.bind("r", lambda e: self._restart())
        self.root.bind("R", lambda e: self._restart())
        self.root.bind("o", lambda e: self._cycle_opacity())
        self.root.bind("O", lambda e: self._cycle_opacity())
        self.root.bind("<Escape>", lambda e: self._close())
        self.root.bind("<Control-q>", lambda e: self._close())
        self.root.bind("<Control-Q>", lambda e: self._close())

    def _toggle_play(self):
        self.is_playing = not self.is_playing
        status = "▶ REPRODUCIENDO" if self.is_playing else "⏸ PAUSA"
        self.canvas.itemconfig(self.status_text,
                               text=f"{status}  |  Espacio=⏯  ↑↓=Vel  ←→=Mover  Esc=Cerrar")

    def _change_speed(self, delta):
        self.speed = max(0.5, min(10.0, self.speed + delta))
        self._update_info()

    def _change_font_size(self, delta):
        self.font_size = max(12, min(60, self.font_size + delta))
        self.text_font.configure(size=self.font_size)
        self._update_info()

    def _manual_scroll(self, px):
        self.scroll_offset = max(0, self.scroll_offset + px)
        self._apply_scroll()

    def _restart(self):
        self.scroll_offset = 0
        self.is_playing = False
        self._apply_scroll()
        self.canvas.itemconfig(self.status_text,
                               text="🔄 REINICIADO  |  Espacio=▶  ↑↓=Vel  Esc=Cerrar")
        self.canvas.coords(self.progress_line, 0, 0, 0, 2)

    def _cycle_opacity(self):
        self.opacity_idx = (self.opacity_idx + 1) % len(self.opacity_levels)
        self.opacity = self.opacity_levels[self.opacity_idx]
        self.root.attributes("-alpha", self.opacity)
        pct = int(self.opacity * 100)
        self.canvas.itemconfig(self.status_text,
                               text=f"👻 Opacidad: {pct}%  |  O=Cambiar  Espacio=⏯  Esc=Cerrar")

    def _update_info(self):
        self.canvas.itemconfig(self.speed_text,
                               text=f"Vel: {self.speed:.1f}  |  Tamaño: {self.font_size}px")

    def _apply_scroll(self):
        bar_h = self.cfg["bar_height"]
        base_y = bar_h // 2
        self.canvas.coords(self.text_item,
                           self.root.winfo_width() // 2,
                           base_y - self.scroll_offset)

        # Update progress
        bbox = self.canvas.bbox(self.text_item)
        if bbox:
            text_total = bbox[3] - bbox[1]
            if text_total > 0:
                pct = min(self.scroll_offset / max(1, text_total - bar_h), 1.0)
                pct = max(0, pct)
                sw = self.root.winfo_width()
                self.canvas.coords(self.progress_line, 0, 0, int(sw * pct), 2)

    def _animate(self):
        if self.is_playing:
            self.scroll_offset += self.speed
            self._apply_scroll()
        self.root.after(33, self._animate)

    def _on_drag_start(self, event):
        self.dragging = True
        self.drag_start_x = event.x_root - self.root.winfo_x()
        self.drag_start_y = event.y_root - self.root.winfo_y()

    def _on_drag_motion(self, event):
        if self.dragging:
            nx = event.x_root - self.drag_start_x
            ny = event.y_root - self.drag_start_y
            self.root.geometry(f"+{nx}+{ny}")

    def _on_drag_end(self, event):
        self.dragging = False

    def _close(self):
        self.cfg["font_size"] = self.font_size
        self.cfg["speed"] = self.speed
        self.cfg["opacity"] = self.opacity
        save_config(self.cfg)
        self.root.destroy()
        SetupWindow()


# ===== MAIN =====
if __name__ == "__main__":
    SetupWindow()
