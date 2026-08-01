"""Automated demo recorder for the Tkinter lab applications.

Drives each GUI application in ``src/`` through a scripted interaction
sequence and captures the live window into an animated GIF under
``assets/demos/``. The apps themselves are executed unmodified; the only
runtime patch is a replacement for ``tkinter.messagebox`` so the normally
blocking native dialogs render inside the window (where the recorder can
see them) and answer themselves automatically.

Usage:
    python scripts/record_demos.py            # record every demo
    python scripts/record_demos.py lab3 lab5  # record a subset

Requires: Windows (uses PIL.ImageGrab), Pillow.
"""

import ctypes
import os
import shutil
import sys
import tempfile
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

from PIL import Image, ImageGrab

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "assets" / "demos"

# Make tkinter coordinates match physical screen pixels for ImageGrab.
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    pass


def walk_widgets(widget):
    yield widget
    for child in widget.winfo_children():
        yield from walk_widgets(child)


def find_button(root, text):
    for w in walk_widgets(root):
        if isinstance(w, tk.Button) and w.cget("text") == text:
            return w
    raise LookupError(f"no button labelled {text!r}")


class Recorder:
    """Captures the client area of a Tk window into GIF frames."""

    def __init__(self, window, interval=110, scale=1.0):
        self.window = window
        self.interval = interval
        self.scale = scale
        self.frames = []
        window.after(150, self.tick)

    def tick(self):
        try:
            self.window.update_idletasks()
            x, y = self.window.winfo_rootx(), self.window.winfo_rooty()
            w, h = self.window.winfo_width(), self.window.winfo_height()
            img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
            if self.scale != 1.0:
                img = img.resize(
                    (round(w * self.scale), round(h * self.scale)),
                    Image.Resampling.LANCZOS,
                )
            self.frames.append(img.convert("RGB"))
            self.window.after(self.interval, self.tick)
        except tk.TclError:
            pass  # window destroyed -> stop recording

    def save(self, path, hold_last=10):
        if not self.frames:
            raise RuntimeError("no frames captured")
        frames = self.frames + [self.frames[-1]] * hold_last
        frames[0].save(
            path,
            save_all=True,
            append_images=frames[1:],
            duration=self.interval,
            loop=0,
            optimize=True,
        )
        print(f"  wrote {path.relative_to(ROOT)} "
              f"({len(frames)} frames, {path.stat().st_size / 1024:.0f} KiB)")


class DialogStub:
    """In-window replacement for tkinter.messagebox dialogs.

    Renders the same title/message the app passes, briefly highlights the
    button that will be 'pressed', then closes and returns the scripted
    answer. ``wait_window`` keeps the call blocking exactly like the native
    dialog, while still pumping the event loop so recording continues.
    """

    def __init__(self, window, answers=(), show_ms=1600):
        self.window = window
        self.answers = list(answers)
        self.show_ms = show_ms

    def _dialog(self, title, message, buttons, chosen, answer):
        top = tk.Toplevel(self.window)
        top.title(title or "Message")
        top.transient(self.window)
        top.resizable(False, False)
        card = tk.Frame(top, bg="white")
        card.pack(fill="both", expand=True)
        tk.Label(card, text=message, bg="white", wraplength=280,
                 font=("Segoe UI", 10), justify="left", padx=16, pady=14).pack()
        row = tk.Frame(card, bg="white")
        row.pack(pady=(0, 12))
        widgets = []
        for label in buttons:
            b = tk.Button(row, text=label, width=8, font=("Segoe UI", 9))
            b.pack(side="left", padx=6)
            widgets.append(b)
        top.update_idletasks()
        x = self.window.winfo_rootx() + (self.window.winfo_width()
                                         - top.winfo_reqwidth()) // 2
        y = self.window.winfo_rooty() + (self.window.winfo_height()
                                         - top.winfo_reqheight()) // 2
        top.geometry(f"+{max(x, 0)}+{max(y, 0)}")
        # The recorded window is topmost, so the dialog must be raised
        # above it to be visible in the capture.
        top.attributes("-topmost", True)
        top.lift()
        top.update()
        top.after(int(self.show_ms * 0.55),
                  lambda: widgets[chosen].config(relief="sunken", bg="#c8dcff"))
        top.after(self.show_ms, top.destroy)
        top.wait_window()
        return answer

    def askyesno(self, title=None, message=None, **kw):
        answer = self.answers.pop(0) if self.answers else True
        return self._dialog(title, message, ("Yes", "No"),
                            0 if answer else 1, answer)

    def showinfo(self, title=None, message=None, **kw):
        return self._dialog(title, message, ("OK",), 0, "ok")

    showerror = showinfo
    showwarning = showinfo


class Automation:
    """Runs (delay_ms, callable) steps sequentially on the Tk event loop.

    The next step is only scheduled after the current one returns, so steps
    that open a blocking dialog cannot be overtaken by later steps.
    """

    def __init__(self, window, steps):
        self.window = window
        self.steps = list(steps)
        self.index = 0

    def start(self):
        self._schedule()

    def _schedule(self):
        if self.index >= len(self.steps):
            return
        delay, fn = self.steps[self.index]
        self.index += 1

        def go():
            try:
                fn()
            except tk.TclError:
                return
            self._schedule()

        self.window.after(delay, go)


def run_lab(labfile, build_steps, out_name, answers=(), scale=1.0, cwd=None):
    """Exec a lab script as __main__ with an instrumented mainloop."""
    print(f"recording {labfile} -> {out_name}")
    code = (SRC / labfile).read_text(encoding="utf-8")
    module_globals = {"__name__": "__main__"}
    original_mainloop = tk.Tk.mainloop
    originals = {name: getattr(messagebox, name)
                 for name in ("askyesno", "showinfo", "showerror", "showwarning")}
    holder = {}

    def instrumented_mainloop(self, n=0):
        tk.Tk.mainloop = original_mainloop
        self.attributes("-topmost", True)
        self.geometry("+60+60")
        self.update()
        recorder = Recorder(self, scale=scale)
        holder["recorder"] = recorder
        stub = DialogStub(self, answers)
        for name in originals:
            setattr(messagebox, name, getattr(stub, name))
        Automation(self, build_steps(self, module_globals)).start()
        original_mainloop(self)

    tk.Tk.mainloop = instrumented_mainloop
    previous_dir = os.getcwd()
    os.chdir(cwd or SRC)
    try:
        exec(compile(code, str(SRC / labfile), "exec"), module_globals)
    finally:
        os.chdir(previous_dir)
        tk.Tk.mainloop = original_mainloop
        for name, fn in originals.items():
            setattr(messagebox, name, fn)
    holder["recorder"].save(OUT / out_name)


# --------------------------------------------------------------------------
# Lab 3 - Tic-Tac-Toe: one decisive game (win highlight + restart dialog),
# then one drawn game (tie highlight + exit dialog).
# --------------------------------------------------------------------------

def lab3_steps(window, g):
    def click(row, col):
        return lambda: window.grid_slaves(row=row, column=col)[0].invoke()

    win_game = [(0, 0), (1, 1), (0, 1), (2, 2), (0, 2)]      # X takes top row
    tie_game = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 0),
                (1, 2), (2, 1), (2, 0), (2, 2)]              # full board, no line
    steps = [(650, click(r, c)) for r, c in win_game]
    steps += [(650, click(r, c)) for r, c in tie_game]
    return steps


# --------------------------------------------------------------------------
# Lab 4 - Calculator: addition, negative multiplication, division by zero.
# --------------------------------------------------------------------------

def lab4_steps(window, g):
    buttons = {w.cget("text"): w for w in walk_widgets(window)
               if isinstance(w, tk.Button)}

    def press(token):
        return lambda: buttons[token].invoke()

    sequence = list("56+44=") + ["C"] + list("-5*3=") + ["C"] + list("9/0=")
    steps = [(900 if t in "=C" else 380, press(t)) for t in sequence]
    steps.append((2000, window.destroy))
    return steps


# --------------------------------------------------------------------------
# Lab 5 - Login system: failed login on unknown account, sign-up through the
# secondary window, then successful login against the pickle store.
# --------------------------------------------------------------------------

def lab5_steps(window, g):
    steps = []

    def type_into(entry_key, text):
        for ch in text:
            steps.append(
                (110, lambda k=entry_key, c=ch: g[k].insert(tk.END, c)))

    def place_signup_window():
        for w in window.winfo_children():
            if isinstance(w, tk.Toplevel):
                w.update_idletasks()
                w.geometry(f"{w.winfo_width()}x{w.winfo_height()}"
                           f"+{window.winfo_rootx() + 45}"
                           f"+{window.winfo_rooty() + 170}")
                w.attributes("-topmost", True)
                w.lift()
                w.update()

    def click_signup_confirm():
        for w in window.winfo_children():
            if isinstance(w, tk.Toplevel):
                find_button(w, "Sign up").invoke()

    type_into("entry_user", "st_chen")
    type_into("entry_pwd", "nycu2023")
    steps.append((700, lambda: find_button(window, "log in").invoke()))
    steps.append((900, lambda: find_button(window, "sign up").invoke()))
    steps.append((250, place_signup_window))
    type_into("entry_new_user", "st_chen")
    type_into("entry_new_pwd", "nycu2023")
    type_into("entry_pwd_confirm", "nycu2023")
    steps.append((700, click_signup_confirm))
    steps.append((900, lambda: find_button(window, "log in").invoke()))
    steps.append((1500, window.destroy))
    return steps


DEMOS = {
    "lab3": lambda: run_lab("Lab3.py", lab3_steps, "lab3_tictactoe.gif",
                            answers=(True, False), scale=0.8),
    "lab4": lambda: run_lab("Lab4.py", lab4_steps, "lab4_calculator.gif"),
    "lab5": lambda: run_lab("Lab5.py", lab5_steps, "lab5_login.gif",
                            answers=(False,), scale=0.85,
                            cwd=_fresh_lab5_dir()),
}


def _fresh_lab5_dir():
    """Run Lab 5 in a scratch dir so each recording starts with an empty
    account store instead of mutating src/user_info.pickle."""
    workdir = Path(tempfile.mkdtemp(prefix="lab5_demo_"))
    shutil.copy(SRC / "nctu.png", workdir / "nctu.png")
    return workdir


def main(argv):
    OUT.mkdir(parents=True, exist_ok=True)
    targets = argv or list(DEMOS)
    for name in targets:
        DEMOS[name]()


if __name__ == "__main__":
    main(sys.argv[1:])
