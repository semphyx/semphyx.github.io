"""Edit the figures of a page interactively.

Usage:  python tools/figedit.py content/notes/numerical/pico2-heat-diffusion/analyze_heat.py

The figure script has to provide:
    DEFAULTS            {figure name: {setting: value}}
    load_settings(name) DEFAULTS overridden by the saved settings
    draw(name, s)       -> matplotlib Figure
    save(name, s)       write the PNG, return its path
    SETTINGS            path of the settings JSON file
The preview is the same drawing as the saved PNG. "保存" writes the PNG and the settings.
"""
import argparse
import base64
import importlib.util
import io
import json
import os
import sys
import tkinter as tk
from tkinter import messagebox, ttk

sys.dont_write_bytecode = True

LEGEND_LOCS = [
    "best", "upper left", "upper center", "upper right", "center left", "center",
    "center right", "lower left", "lower center", "lower right",
]
LABELS = {
    "width": "幅 [inch]",
    "height": "高さ [inch]",
    "title": "タイトル",
    "font_size": "文字の大きさ",
    "legend_size": "凡例の文字の大きさ",
    "line_width": "線の太さ",
    "marker_size": "記号の大きさ",
    "r_values": "r の値(カンマ区切り、4 個まで)",
    "steps": "時間の歩数",
    "xlabel": "横軸の名前",
    "ylabel": "縦軸の名前",
    "xlim": "横軸の範囲(最小, 最大。空欄は自動)",
    "ylim": "縦軸の範囲(最小, 最大。空欄は自動)",
    "legend_loc": "凡例の位置",
    "legend_columns": "凡例の列数",
}
PREVIEW_DPI = 100
DELAY_MS = 700  # redraw this long after the last key press


def load_module(path):
    path = os.path.abspath(path)
    sys.path.insert(0, os.path.dirname(path))
    spec = importlib.util.spec_from_file_location("figure_script", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def to_text(value):
    if isinstance(value, list):
        return ", ".join("%g" % v if isinstance(v, (int, float)) else str(v) for v in value)
    return str(value)


def from_text(key, text, default):
    """Convert the text of one field to the type of its default value."""
    if key in ("xlim", "ylim"):
        parts = [p.strip() for p in text.split(",") if p.strip()]
        if not parts:
            return []
        if len(parts) != 2:
            raise ValueError("最小, 最大 の 2 つを入れてください")
        low, high = float(parts[0]), float(parts[1])
        if low == high:
            raise ValueError("最小と最大を別の値にしてください")
        return [low, high]
    if isinstance(default, list):
        return [p.strip() for p in text.split(",") if p.strip()]
    if isinstance(default, int) and not isinstance(default, bool):
        value = int(text)
        if value < 1:
            raise ValueError("1 以上の整数にしてください")
        return value
    if isinstance(default, float):
        value = float(text)
        if value <= 0:
            raise ValueError("正の数にしてください")
        return value
    return text


class Editor:
    def __init__(self, root, module):
        self.root, self.module = root, module
        self.settings = {n: module.load_settings(n) for n in module.DEFAULTS}
        self.saved = {n: dict(s) for n, s in self.settings.items()}
        self.name = next(iter(module.DEFAULTS))
        self.vars = {}
        self.job = None
        self.image = None

        root.title("図の編集")
        left = ttk.Frame(root, padding=8)
        left.pack(side="left", fill="y")
        right = ttk.Frame(root, padding=8)
        right.pack(side="left", fill="both", expand=True)

        ttk.Label(left, text="図").pack(anchor="w")
        self.chooser = ttk.Combobox(left, values=list(module.DEFAULTS), state="readonly", width=34)
        self.chooser.set(self.name)
        self.chooser.pack(fill="x", pady=(0, 8))
        self.chooser.bind("<<ComboboxSelected>>", lambda e: self.select(self.chooser.get()))

        self.form = ttk.Frame(left)
        self.form.pack(fill="x")

        buttons = ttk.Frame(left)
        buttons.pack(fill="x", pady=8)
        ttk.Button(buttons, text="保存", command=self.save).pack(side="left")
        ttk.Button(buttons, text="保存した状態に戻す", command=self.revert).pack(side="left", padx=4)
        ttk.Button(buttons, text="初期値", command=self.reset).pack(side="left")

        self.status = ttk.Label(left, text="", wraplength=300, justify="left")
        self.status.pack(fill="x")
        self.preview = ttk.Label(right)
        self.preview.pack(anchor="nw")

        root.bind("<Return>", lambda e: self.apply())
        root.bind("<Control-s>", lambda e: self.save())
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.build_form()
        self.apply()

    def build_form(self):
        for child in self.form.winfo_children():
            child.destroy()
        self.vars = {}
        for row, key in enumerate(self.module.DEFAULTS[self.name]):
            ttk.Label(self.form, text=LABELS.get(key, key)).grid(row=2 * row, column=0, sticky="w")
            var = tk.StringVar(value=to_text(self.settings[self.name][key]))
            if key == "legend_loc":
                widget = ttk.Combobox(self.form, textvariable=var, values=LEGEND_LOCS, state="readonly")
            else:
                widget = ttk.Entry(self.form, textvariable=var)
            widget.grid(row=2 * row + 1, column=0, sticky="ew")
            var.trace_add("write", lambda *a: self.schedule())
            self.vars[key] = var
        self.form.columnconfigure(0, weight=1, minsize=300)

    def schedule(self):
        if self.job:
            self.root.after_cancel(self.job)
        self.job = self.root.after(DELAY_MS, self.apply)

    def read_form(self):
        defaults = self.module.DEFAULTS[self.name]
        values = {}
        for key, var in self.vars.items():
            try:
                values[key] = from_text(key, var.get(), defaults[key])
            except ValueError as error:
                raise ValueError("%s: %s" % (LABELS.get(key, key), error))
        return values

    def apply(self):
        """Redraw the preview from the form. Returns True if it worked."""
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None
        fig = None
        try:
            values = self.read_form()
            fig = self.module.draw(self.name, values)
            buffer = io.BytesIO()
            fig.savefig(buffer, format="png", dpi=PREVIEW_DPI)
        except Exception as error:  # a half-typed value must not close the window
            self.status.configure(text="描けません: %s" % error, foreground="#b00020")
            return False
        finally:
            if fig is not None:
                import matplotlib.pyplot as plt  # backend already chosen by the figure script
                plt.close(fig)
        self.settings[self.name] = values
        self.image = tk.PhotoImage(data=base64.b64encode(buffer.getvalue()))
        self.preview.configure(image=self.image)
        texts = [str(values.get(k, "")) for k in ("title", "xlabel", "ylabel")]
        note = "" if all(t.isascii() for t in texts) else "\n注意: 図の規約では、図の中の文字は英語(ASCII)です。"
        changed = "未保存の変更があります。" if self.dirty() else "保存済みの状態です。"
        self.status.configure(text=changed + note, foreground="")
        return True

    def dirty(self):
        return any(self.settings[n] != self.saved[n] for n in self.settings)

    def select(self, name):
        self.apply()
        self.name = name
        self.chooser.set(name)
        self.build_form()
        self.apply()

    def save(self):
        if not self.apply():
            return
        stored = {}
        if os.path.exists(self.module.SETTINGS):
            with open(self.module.SETTINGS, encoding="utf-8") as f:
                stored = json.load(f)
        paths = []
        for name, values in self.settings.items():
            if name != self.name and values == self.saved[name]:
                continue
            paths.append(self.module.save(name, values))
            stored[name] = values
            self.saved[name] = dict(values)
        with open(self.module.SETTINGS, "w", encoding="utf-8", newline="\n") as f:
            json.dump(stored, f, ensure_ascii=False, indent=2)
            f.write("\n")
        self.status.configure(text="保存しました:\n" + "\n".join(os.path.basename(p) for p in paths),
                              foreground="")

    def replace(self, values):
        self.settings[self.name] = dict(values)
        self.build_form()
        self.apply()

    def revert(self):
        self.replace(self.saved[self.name])

    def reset(self):
        self.replace(self.module.DEFAULTS[self.name])

    def close(self):
        self.apply()
        if not self.dirty() or messagebox.askyesno("終了", "保存していない変更があります。終了しますか?"):
            self.root.destroy()


def main():
    parser = argparse.ArgumentParser(description="図の編集画面")
    parser.add_argument("script", help="図を描くスクリプト(analyze_heat.py など)")
    args = parser.parse_args()
    module = load_module(args.script)
    root = tk.Tk()
    Editor(root, module)
    root.mainloop()


if __name__ == "__main__":
    main()
