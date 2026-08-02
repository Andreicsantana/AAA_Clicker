"""
AAA Clicker - Autoclicker com painel gráfico
-----------------------------------------------
Requisitos (instalar antes de rodar ou compilar):
    pip install pynput

Como gerar o .exe (no Windows): veja o README.md.

Funcionalidades:
    - Modo "Clique do mouse": clica um botão do mouse em intervalo configurável.
    - Modo "Sequência de teclado": pressiona uma sequência de teclas em ordem
      repetidamente. Cada tecla da sequência é definida clicando no slot e
      pressionando a tecla desejada (funciona com letras, números, espaço,
      teclas de função, etc. - não é mais necessário digitar o nome da tecla).
    - Atalho de iniciar/parar totalmente customizável, incluindo combinações
      como Shift+F6, Ctrl+Alt+Q, etc. (também definido por captura de tecla).
    - ESC sempre para a rotina imediatamente, como segurança.
    - Todas as preferências são salvas automaticamente em
      "autoclicker_config.json", na mesma pasta do executável/script, e
      recarregadas na próxima vez que abrir.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import json
import os
import sys

from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Key, KeyCode, Listener as KeyboardListener, Controller as KeyboardController

mouse = MouseController()
keyboard = KeyboardController()

BUTTON_MAP = {
    "Esquerdo": Button.left,
    "Direito": Button.right,
    "Meio": Button.middle,
}

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_PATH = os.path.join(BASE_DIR, "autoclicker_config.json")

DEFAULT_CONFIG = {
    "mode": "mouse",
    "hours": "0",
    "minutes": "0",
    "seconds": "0",
    "millis": "100",
    "mouse_button": "Esquerdo",
    "click_type": "Único",
    "limited": False,
    "count": "10",
    "key_sequence": ["1", "2", "3", "4", "5"],
    "hotkey_modifiers": ["shift"],
    "hotkey_key": "f6",
}

MODIFIER_KEYS = {
    "shift": {Key.shift, Key.shift_l, Key.shift_r},
    "ctrl": {Key.ctrl, Key.ctrl_l, Key.ctrl_r},
    "alt": {Key.alt, Key.alt_l, Key.alt_r},
}


def resolve_key(name):
    """Converte um nome de tecla (string) em objeto Key/KeyCode do pynput."""
    if name is None:
        return None
    name = name.strip().lower()
    if not name:
        return None
    if hasattr(Key, name):
        return getattr(Key, name)
    if len(name) == 1:
        return KeyCode.from_char(name)
    return None


class AutoClickerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AAA Clicker")
        self.root.geometry("400x600")
        self.root.resizable(False, False)

        self.running = False
        self.worker_thread = None

        self.config = self._load_config()

        self.currently_pressed_modifiers = set()

        # Captura de atalho (iniciar/parar)
        self.recording_hotkey = False
        self.recorded_modifiers = set()
        self.recorded_key = None

        # Captura de tecla da sequência (índice do slot em captura, ou None)
        self.recording_sequence_index = None

        # Lista de teclas da sequência (strings, ex: "w", "space", "1")
        self.sequence_keys = list(self.config.get("key_sequence") or [])
        self.sequence_slot_widgets = []  # lista de (frame, botao)

        self._build_ui()
        self._start_key_listener()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    # ---------------- Config ----------------
    def _load_config(self):
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                cfg = DEFAULT_CONFIG.copy()
                cfg.update(loaded)
                # Compatibilidade com configs antigos (key_sequence como string "1,2,3")
                if isinstance(cfg.get("key_sequence"), str):
                    cfg["key_sequence"] = [k.strip() for k in cfg["key_sequence"].split(",") if k.strip()]
                return cfg
            except Exception:
                pass
        return DEFAULT_CONFIG.copy()

    def _save_config(self):
        cfg = {
            "mode": self.mode.get(),
            "hours": self.hours.get(),
            "minutes": self.minutes.get(),
            "seconds": self.seconds.get(),
            "millis": self.millis.get(),
            "mouse_button": self.button_choice.get(),
            "click_type": self.click_type.get(),
            "limited": self.limited.get(),
            "count": self.count_var.get(),
            "key_sequence": self.sequence_keys,
            "hotkey_modifiers": self.hotkey_modifiers,
            "hotkey_key": self.hotkey_key,
        }
        try:
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(cfg, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print("Erro ao salvar config:", e)

    def _on_close(self):
        self._save_config()
        self.root.destroy()

    # ---------------- UI ----------------
    def _build_ui(self):
        pad = {"padx": 10, "pady": 6}
        cfg = self.config

        outer = ttk.Frame(self.root)
        outer.pack(fill="both", expand=True, **pad)

        ttk.Label(outer, text="Modo", font=("", 10, "bold")).pack(anchor="w")
        self.mode = tk.StringVar(value=cfg["mode"])
        mode_frame = ttk.Frame(outer)
        mode_frame.pack(anchor="w", pady=(0, 10))
        ttk.Radiobutton(mode_frame, text="Clique do mouse", variable=self.mode,
                         value="mouse", command=self._refresh_mode).pack(side="left")
        ttk.Radiobutton(mode_frame, text="Sequência de teclado", variable=self.mode,
                         value="keyboard", command=self._refresh_mode).pack(side="left", padx=(10, 0))

        ttk.Label(outer, text="Intervalo entre ações", font=("", 10, "bold")).pack(anchor="w")
        interval_frame = ttk.Frame(outer)
        interval_frame.pack(anchor="w", pady=(0, 10))

        self.hours = tk.StringVar(value=cfg["hours"])
        self.minutes = tk.StringVar(value=cfg["minutes"])
        self.seconds = tk.StringVar(value=cfg["seconds"])
        self.millis = tk.StringVar(value=cfg["millis"])

        for i, (label, var) in enumerate([
            ("h", self.hours), ("min", self.minutes),
            ("s", self.seconds), ("ms", self.millis)
        ]):
            ttk.Entry(interval_frame, textvariable=var, width=5).grid(row=0, column=i * 2)
            ttk.Label(interval_frame, text=label).grid(row=0, column=i * 2 + 1, padx=(2, 8))

        # ---- Painel modo mouse ----
        self.mouse_frame = ttk.LabelFrame(outer, text="Configuração do mouse")
        self.mouse_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(self.mouse_frame, text="Botão do mouse").grid(row=0, column=0, sticky="w", padx=8, pady=(6, 0))
        self.button_choice = tk.StringVar(value=cfg["mouse_button"])
        ttk.Combobox(self.mouse_frame, textvariable=self.button_choice,
                     values=list(BUTTON_MAP.keys()), state="readonly", width=14
                     ).grid(row=1, column=0, sticky="w", padx=8, pady=(0, 6))

        ttk.Label(self.mouse_frame, text="Tipo de clique").grid(row=0, column=1, sticky="w", padx=8, pady=(6, 0))
        self.click_type = tk.StringVar(value=cfg["click_type"])
        ttk.Combobox(self.mouse_frame, textvariable=self.click_type,
                     values=["Único", "Duplo"], state="readonly", width=14
                     ).grid(row=1, column=1, sticky="w", padx=8, pady=(0, 6))

        # ---- Painel modo teclado (captura por clique) ----
        self.keyboard_frame = ttk.LabelFrame(outer, text="Sequência de teclas")
        self.keyboard_frame.pack(fill="x", pady=(0, 10))

        ttk.Label(self.keyboard_frame,
                  text="Clique em um slot e pressione a tecla desejada. A ordem\né a ordem em que as teclas serão pressionadas.",
                  foreground="gray", justify="left").grid(row=0, column=0, sticky="w", padx=8, pady=(6, 6))

        self.sequence_slots_container = ttk.Frame(self.keyboard_frame)
        self.sequence_slots_container.grid(row=1, column=0, sticky="w", padx=8, pady=(0, 4))

        add_frame = ttk.Frame(self.keyboard_frame)
        add_frame.grid(row=2, column=0, sticky="w", padx=8, pady=(4, 8))
        ttk.Button(add_frame, text="+ Adicionar tecla", command=self._add_sequence_slot).pack(side="left")

        self._rebuild_sequence_ui()

        # ---- Quantidade limitada ----
        self.limited = tk.BooleanVar(value=cfg["limited"])
        ttk.Checkbutton(outer, text="Número fixo de repetições", variable=self.limited,
                         command=self._toggle_count).pack(anchor="w")
        self.count_var = tk.StringVar(value=cfg["count"])
        self.count_entry = ttk.Entry(outer, textvariable=self.count_var, width=8,
                                      state="normal" if cfg["limited"] else "disabled")
        self.count_entry.pack(anchor="w", pady=(2, 10))

        # ---- Atalho customizável ----
        ttk.Label(outer, text="Atalho para iniciar/parar", font=("", 10, "bold")).pack(anchor="w")
        hotkey_frame = ttk.Frame(outer)
        hotkey_frame.pack(anchor="w", pady=(2, 10), fill="x")

        self.hotkey_modifiers = list(cfg["hotkey_modifiers"])
        self.hotkey_key = cfg["hotkey_key"]

        self.hotkey_display_var = tk.StringVar(value=self._format_hotkey())
        ttk.Label(hotkey_frame, textvariable=self.hotkey_display_var,
                  font=("Consolas", 11, "bold"), foreground="#2b6cb0").pack(side="left")
        ttk.Button(hotkey_frame, text="Alterar...", command=self._start_hotkey_recording
                   ).pack(side="left", padx=(10, 0))

        # ---- Status + botão ----
        self.status_label = ttk.Label(outer, text="Status: Parado", foreground="red")
        self.status_label.pack(anchor="w", pady=(4, 4))

        self.toggle_btn = ttk.Button(outer, text="Iniciar", command=self.toggle)
        self.toggle_btn.pack(fill="x")

        ttk.Label(outer, text="ESC = parar imediatamente | O atalho acima também alterna",
                  foreground="gray").pack(anchor="w", pady=(8, 0))

        self._refresh_mode()

    def _refresh_mode(self):
        if self.mode.get() == "mouse":
            self.mouse_frame.pack(fill="x", pady=(0, 10))
            self.keyboard_frame.forget()
        else:
            self.keyboard_frame.pack(fill="x", pady=(0, 10))
            self.mouse_frame.forget()

    def _toggle_count(self):
        self.count_entry.config(state="normal" if self.limited.get() else "disabled")

    def _format_hotkey(self):
        parts = [m.capitalize() for m in self.hotkey_modifiers] + [self.hotkey_key.upper()]
        return " + ".join(parts)

    # ---------------- Sequência de teclas (UI dinâmica) ----------------
    def _rebuild_sequence_ui(self):
        for frame, _btn in self.sequence_slot_widgets:
            frame.destroy()
        self.sequence_slot_widgets = []

        for idx, key_name in enumerate(self.sequence_keys):
            slot_frame = ttk.Frame(self.sequence_slots_container)
            slot_frame.grid(row=idx // 5, column=idx % 5, padx=4, pady=4)

            label_text = self._display_key_name(key_name)
            btn = tk.Button(slot_frame, text=label_text, width=6, height=2,
                             relief="raised", bg="#f0f0f0",
                             command=lambda i=idx: self._start_sequence_capture(i))
            btn.pack()

            remove_btn = ttk.Button(slot_frame, text="x", width=2,
                                     command=lambda i=idx: self._remove_sequence_slot(i))
            remove_btn.pack()

            self.sequence_slot_widgets.append((slot_frame, btn))

    @staticmethod
    def _display_key_name(key_name):
        if not key_name:
            return "Clique"
        names = {
            "space": "Espaço", "esc": "Esc", "tab": "Tab",
            "caps_lock": "Caps", "shift": "Shift", "ctrl": "Ctrl", "alt": "Alt",
        }
        return names.get(key_name, key_name.upper())

    def _add_sequence_slot(self):
        self.sequence_keys.append(None)
        self._rebuild_sequence_ui()
        # já entra em modo de captura no slot recém-criado
        self._start_sequence_capture(len(self.sequence_keys) - 1)

    def _remove_sequence_slot(self, index):
        if 0 <= index < len(self.sequence_keys):
            del self.sequence_keys[index]
        if self.recording_sequence_index == index:
            self.recording_sequence_index = None
        self._rebuild_sequence_ui()

    def _start_sequence_capture(self, index):
        self.recording_sequence_index = index
        _frame, btn = self.sequence_slot_widgets[index]
        btn.config(text="...", bg="#ffe58a")

    def _finish_sequence_capture(self, index, key_name):
        if 0 <= index < len(self.sequence_keys):
            self.sequence_keys[index] = key_name
        self.recording_sequence_index = None
        self._rebuild_sequence_ui()

    # ---------------- Gravação de atalho ----------------
    def _start_hotkey_recording(self):
        self.recording_hotkey = True
        self.recorded_modifiers = set()
        self.recorded_key = None
        self.hotkey_display_var.set("Pressione a combinação desejada...")

    def _finish_hotkey_recording(self):
        if not self.recorded_key:
            self.hotkey_display_var.set(self._format_hotkey())
            return
        self.hotkey_modifiers = sorted(self.recorded_modifiers)
        self.hotkey_key = self.recorded_key
        self.recording_hotkey = False
        self.hotkey_display_var.set(self._format_hotkey())

    # ---------------- Início/Parada ----------------
    def _get_interval(self):
        try:
            h = float(self.hours.get() or 0)
            m = float(self.minutes.get() or 0)
            s = float(self.seconds.get() or 0)
            ms = float(self.millis.get() or 0)
            total = h * 3600 + m * 60 + s + ms / 1000
            return max(total, 0.001)
        except ValueError:
            messagebox.showerror("Erro", "Valores de intervalo inválidos.")
            return None

    def toggle(self):
        if self.running:
            self.stop()
        else:
            self.start()

    def start(self):
        interval = self._get_interval()
        if interval is None:
            return

        limited = self.limited.get()
        try:
            count = int(self.count_var.get()) if limited else None
        except ValueError:
            messagebox.showerror("Erro", "Número de repetições inválido.")
            return

        if self.mode.get() == "mouse":
            button = BUTTON_MAP[self.button_choice.get()]
            double = self.click_type.get() == "Duplo"
            self.running = True
            self.status_label.config(text="Status: Rodando", foreground="green")
            self.toggle_btn.config(text="Parar")
            self.worker_thread = threading.Thread(
                target=self._mouse_loop, args=(interval, button, double, count), daemon=True
            )
        else:
            resolved = []
            for k in self.sequence_keys:
                rk = resolve_key(k)
                if rk is None:
                    messagebox.showerror("Erro", "Configure todas as teclas da sequência (ou remova os slots vazios).")
                    return
                resolved.append(rk)
            if not resolved:
                messagebox.showerror("Erro", "Adicione ao menos uma tecla na sequência.")
                return
            self.running = True
            self.status_label.config(text="Status: Rodando", foreground="green")
            self.toggle_btn.config(text="Parar")
            self.worker_thread = threading.Thread(
                target=self._keyboard_loop, args=(interval, resolved, count), daemon=True
            )

        self.worker_thread.start()

    def stop(self):
        self.running = False
        self.status_label.config(text="Status: Parado", foreground="red")
        self.toggle_btn.config(text="Iniciar")

    def _mouse_loop(self, interval, button, double, count):
        done = 0
        while self.running:
            mouse.click(button, 2 if double else 1)
            done += 1
            if count is not None and done >= count:
                self.root.after(0, self.stop)
                break
            time.sleep(interval)

    def _keyboard_loop(self, interval, keys, count):
        done = 0
        idx = 0
        n = len(keys)
        while self.running:
            k = keys[idx % n]
            keyboard.press(k)
            keyboard.release(k)
            idx += 1
            done += 1
            if count is not None and done >= count:
                self.root.after(0, self.stop)
                break
            time.sleep(interval)

    # ---------------- Listener global de teclado ----------------
    def _start_key_listener(self):
        def on_press(key):
            # Captura de tecla para um slot da sequência
            if self.recording_sequence_index is not None:
                if key == Key.esc:
                    # ESC cancela a captura em vez de virar tecla da sequência
                    idx = self.recording_sequence_index
                    self.root.after(0, lambda: self._finish_sequence_capture(idx, self.sequence_keys[idx]))
                    return
                key_name = self._key_to_name(key)
                if key_name:
                    idx = self.recording_sequence_index
                    self.root.after(0, lambda: self._finish_sequence_capture(idx, key_name))
                return

            # Captura de atalho (iniciar/parar)
            if self.recording_hotkey:
                for name, keyset in MODIFIER_KEYS.items():
                    if key in keyset:
                        self.recorded_modifiers.add(name)
                        return
                key_name = self._key_to_name(key)
                if key_name:
                    self.recorded_key = key_name
                    self.root.after(0, self._finish_hotkey_recording)
                return

            # ESC sempre para
            if key == Key.esc:
                self.root.after(0, self.stop)
                return

            # Rastreia modificadores pressionados
            for name, keyset in MODIFIER_KEYS.items():
                if key in keyset:
                    self.currently_pressed_modifiers.add(name)
                    return

            # Verifica se bate com o atalho configurado
            key_name = self._key_to_name(key)
            if key_name == self.hotkey_key and set(self.hotkey_modifiers) == self.currently_pressed_modifiers:
                self.root.after(0, self.toggle)

        def on_release(key):
            for name, keyset in MODIFIER_KEYS.items():
                if key in keyset:
                    self.currently_pressed_modifiers.discard(name)
                    return

        listener = KeyboardListener(on_press=on_press, on_release=on_release)
        listener.daemon = True
        listener.start()

    @staticmethod
    def _key_to_name(key):
        try:
            if hasattr(key, "char") and key.char is not None:
                return key.char.lower()
            return key.name.lower()
        except Exception:
            return None


if __name__ == "__main__":
    root = tk.Tk()
    app = AutoClickerApp(root)
    root.mainloop()
