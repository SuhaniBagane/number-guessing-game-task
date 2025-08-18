import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import random
from main import GuessNumberGame, DIFFICULTIES

FUN_LINES = [
    "Every wrong guess is one step closer to the right one! 💪",
    "Tip: Split the range in half — binary search FTW! 🧠",
    "Fun fact: 73 is the best number (according to Sheldon).",
    "Stay curious. Keep guessing. You’ve got this! ✨",
    "Prime numbers are the atoms of arithmetic. 🔢",
    "Small steps lead to big wins — one guess at a time. 🚀",
]

BEST_FILE = "best_scores.json"

def load_best_scores():
    if os.path.exists(BEST_FILE):
        try:
            with open(BEST_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_best_scores(data):
    try:
        with open(BEST_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception:
        pass

def bg_for_diff(diff):
    # dynamic background by closeness
    # 0 = green, <=5 hot orange, <=15 warm yellow, else cool blue
    if diff == 0:
        return "#81C784"  # green
    if diff <= 5:
        return "#FFAB91"  # hot
    if diff <= 15:
        return "#FFE082"  # warm
    return "#90CAF9"      # cool

class GuessGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Task 2: Guess the Number 🎯")
        self.geometry("560x520")
        self.minsize(560, 520)

        self.best_scores = load_best_scores()

        # Top frame (so we can recolor easily)
        self.bg_frame = tk.Frame(self, bg="#E3F2FD")
        self.bg_frame.pack(fill="both", expand=True)

        title = tk.Label(self.bg_frame, text="Guess the Number",
                         font=("Segoe UI", 18, "bold"), bg=self.bg_frame["bg"])
        title.pack(pady=(12, 4))

        # Difficulty
        row_top = tk.Frame(self.bg_frame, bg=self.bg_frame["bg"])
        row_top.pack(pady=4)
        tk.Label(row_top, text="Difficulty:", font=("Segoe UI", 11),
                 bg=row_top["bg"]).grid(row=0, column=0, padx=6)
        self.diff_var = tk.StringVar(value="Medium (1–100)")
        self.diff_combo = ttk.Combobox(
            row_top, textvariable=self.diff_var, state="readonly", width=20,
            values=list(DIFFICULTIES.keys())
        )
        self.diff_combo.grid(row=0, column=1, padx=4)
        self.diff_combo.bind("<<ComboboxSelected>>", self.change_difficulty)

        # Best score
        self.best_label = tk.Label(self.bg_frame, text="", font=("Segoe UI", 10, "italic"),
                                   bg=self.bg_frame["bg"], fg="#555")
        self.best_label.pack()
        self.update_best_label()

        # Entry + Submit
        row_mid = tk.Frame(self.bg_frame, bg=self.bg_frame["bg"])
        row_mid.pack(pady=8)
        tk.Label(row_mid, text="Your guess:", font=("Segoe UI", 12),
                 bg=row_mid["bg"]).grid(row=0, column=0, padx=(6,4))
        self.entry = tk.Entry(row_mid, width=12, font=("Segoe UI", 13))
        self.entry.grid(row=0, column=1, padx=4)
        self.entry.bind("<Return>", lambda e: self.submit_guess())

        self.submit_btn = tk.Button(row_mid, text="Submit",
                                    font=("Segoe UI", 11, "bold"),
                                    command=self.submit_guess, cursor="hand2")
        self.submit_btn.grid(row=0, column=2, padx=8)

        # Feedback + attempts + range hint
        self.feedback = tk.Label(self.bg_frame, text="I’m thinking of a number...",
                                 font=("Segoe UI", 12), bg=self.bg_frame["bg"])
        self.feedback.pack(pady=6)

        self.attempts_label = tk.Label(self.bg_frame, text="Attempts: 0",
                                       font=("Segoe UI", 11), bg=self.bg_frame["bg"])
        self.attempts_label.pack()

        self.range_label = tk.Label(self.bg_frame, text="", font=("Segoe UI", 11),
                                    bg=self.bg_frame["bg"])
        self.range_label.pack(pady=(0, 6))

        # Fun line
        self.fun_label = tk.Label(self.bg_frame, text=random.choice(FUN_LINES),
                                  wraplength=480, justify="center",
                                  font=("Segoe UI", 10, "italic"), fg="#444",
                                  bg=self.bg_frame["bg"])
        self.fun_label.pack(pady=6)

        # Buttons: reset
        row_btns = tk.Frame(self.bg_frame, bg=self.bg_frame["bg"])
        row_btns.pack(pady=8)
        self.reset_btn = tk.Button(row_btns, text="New Game", font=("Segoe UI", 11),
                                   command=self.reset_game, cursor="hand2")
        self.reset_btn.grid(row=0, column=0, padx=6)

        # Canvas for confetti celebration
        self.canvas = tk.Canvas(self.bg_frame, width=500, height=180,
                                bg=self.bg_frame["bg"], highlightthickness=0)
        self.canvas.pack(pady=6)

        # Create the game AFTER all UI is ready
        low, high = DIFFICULTIES[self.diff_var.get()]
        self.game = GuessNumberGame(low, high)
        self.update_range_label()

        # confetti state
        self.confetti_items = []

    # ---------- helpers ----------
    def update_best_label(self):
        key = self.diff_var.get()
        best = self.best_scores.get(key)
        if best:
            self.best_label.config(text=f"Best Score ({key}): {best} attempts")
        else:
            self.best_label.config(text=f"Best Score ({key}): —")

    def update_range_label(self):
        self.range_label.config(
            text=f"Try between {self.game.min_hint} and {self.game.max_hint}"
        )

    def repaint_theme(self, diff):
        color = bg_for_diff(diff)
        self.bg_frame.configure(bg=color)
        # recolor children
        for w in self.bg_frame.winfo_children():
            self._apply_bg(w, color)
        self.canvas.configure(bg=color)

    def _apply_bg(self, widget, color):
        try:
            widget.configure(bg=color)
        except tk.TclError:
            pass
        for child in widget.winfo_children():
            self._apply_bg(child, color)

    # ---------- events ----------
    def change_difficulty(self, _evt=None):
        low, high = DIFFICULTIES[self.diff_var.get()]
        self.game.reset_game(low, high)
        self.entry.delete(0, tk.END)
        self.feedback.config(text="New range, new secret number!")
        self.attempts_label.config(text="Attempts: 0")
        self.fun_label.config(text=random.choice(FUN_LINES))
        self.update_range_label()
        self.repaint_theme(9999)  # cool default
        self.update_best_label()
        self.clear_confetti()

    def submit_guess(self):
        raw = self.entry.get().strip()
        if not raw:
            messagebox.showwarning("Input needed", "Please enter a number.")
            return
        try:
            guess = int(raw)
        except ValueError:
            messagebox.showerror("Invalid input", "Please enter a whole number.")
            return

        result = self.game.check_guess(guess)

        # out-of-range
        if result["status"] == "out_of_range":
            self.feedback.config(text=result["message"])
            self.fun_label.config(text=random.choice(FUN_LINES))
            self.repaint_theme(9999)  # cool
            return

        # common updates
        self.attempts_label.config(text=f"Attempts: {result['attempts']}")
        self.update_range_label()
        self.fun_label.config(text=random.choice(FUN_LINES))

        # feedback + color
        self.feedback.config(text=result["message"])
        diff = result["diff"] if result["diff"] is not None else 9999
        self.repaint_theme(diff)

        if result["status"] == "correct":
            self.entry.delete(0, tk.END)
            self.celebrate()
            self.update_best_score()

    def reset_game(self):
        low, high = DIFFICULTIES[self.diff_var.get()]
        self.game.reset_game(low, high)
        self.entry.delete(0, tk.END)
        self.feedback.config(text="New game started. Good luck!")
        self.attempts_label.config(text="Attempts: 0")
        self.update_range_label()
        self.fun_label.config(text=random.choice(FUN_LINES))
        self.repaint_theme(9999)  # cool
        self.clear_confetti()

    # ---------- best scores ----------
    def update_best_score(self):
        key = self.diff_var.get()
        best = self.best_scores.get(key)
        if best is None or self.game.attempts < best:
            self.best_scores[key] = self.game.attempts
            save_best_scores(self.best_scores)
            self.update_best_label()

    # ---------- confetti ----------
    def celebrate(self):
        self.clear_confetti()
        width = int(self.canvas["width"])
        height = int(self.canvas["height"])
        for _ in range(60):
            x = random.randint(0, width)
            size = random.randint(4, 10)
            color = random.choice(["#F44336", "#E91E63", "#9C27B0", "#3F51B5",
                                   "#03A9F4", "#009688", "#8BC34A", "#FFC107"])
            item = self.canvas.create_oval(x, -10, x+size, -10+size, fill=color, outline="")
            speed = random.uniform(2.0, 5.0)
            self.confetti_items.append((item, speed))
        self.animate_confetti()

    def animate_confetti(self):
        if not self.confetti_items:
            return
        height = int(self.canvas["height"])
        still = []
        for item, speed in self.confetti_items:
            self.canvas.move(item, 0, speed)
            x1, y1, x2, y2 = self.canvas.coords(item)
            if y1 < height + 10:
                still.append((item, speed))
        self.confetti_items = still
        if self.confetti_items:
            self.after(30, self.animate_confetti)

    def clear_confetti(self):
        for item, _ in self.confetti_items:
            self.canvas.delete(item)
        self.confetti_items = []

if __name__ == "__main__":
    app = GuessGUI()
    app.mainloop()
