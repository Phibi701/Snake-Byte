import random
import subprocess
import tkinter as tk
from tkinter import messagebox
import os
import sys

CELL, COLS, ROWS = 20, 30, 20
WIDTH, HEIGHT = CELL * COLS, CELL * ROWS
START_SPEED = 115

BG, PANEL, GRID = "#101820", "#172631", "#1d303d"
TEXT, MUTED, ACCENT = "#F2F6F8", "#A9BAC5", "#35C96B"
SNAKE_HEAD, SNAKE_BODY, FOOD_COLOR = "#7CFF6B", "#35C96B", "#FF5C70"

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BACKEND = os.path.join(BASE_DIR, "snake_backend.exe")

# One persistent C++ backend process.
BACKEND_PROCESS = None


def start_backend():
    global BACKEND_PROCESS

    if BACKEND_PROCESS is not None:
        if BACKEND_PROCESS.poll() is None:
            return

    try:
        options = {}

        if os.name == "nt":
            options["creationflags"] = subprocess.CREATE_NO_WINDOW

        BACKEND_PROCESS = subprocess.Popen(
            [BACKEND, "server"],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            bufsize=1,
            cwd=BASE_DIR,
            **options
        )

    except FileNotFoundError:
        messagebox.showerror(
            "C++ backend not found",
            "snake_backend.exe could not be found.\n\n"
            "Make sure it is in the same folder as SnakeByte.exe."
        )
        raise


def backend_call(*args):
    global BACKEND_PROCESS

    try:
        start_backend()

        command = " ".join(map(str, args))

        BACKEND_PROCESS.stdin.write(command + "\n")
        BACKEND_PROCESS.stdin.flush()

        result = BACKEND_PROCESS.stdout.readline()

        if result == "":
            raise RuntimeError("The C++ backend stopped unexpectedly.")

        result = result.strip()

        if result == "ERROR":
            raise RuntimeError("The C++ backend returned an error.")

        return result

    except (BrokenPipeError, OSError, RuntimeError) as error:
        messagebox.showerror(
            "Backend error",
            "The C++ backend could not complete an operation.\n\n"
            + str(error)
        )
        raise


class SnakeGame:

    def __init__(self, root):
        self.root = root

        root.title("SNAKE BYTE | Data Structures Game")
        root.configure(bg=BG)
        root.resizable(False, False)

        self.direction = (1, 0)
        self.next_direction = (1, 0)

        self.snake = [(10, 10), (9, 10), (8, 10)]

        self.score = 0
        self.speed = START_SPEED

        self.running = False
        self.game_over = False

        self.after_id = None
        self.food = None

        self.build_interface()
        self.place_food()
        self.refresh_leaderboard()
        self.draw()

        for key, direction in {
            "<Up>": (0, -1),
            "<Down>": (0, 1),
            "<Left>": (-1, 0),
            "<Right>": (1, 0),
            "w": (0, -1),
            "s": (0, 1),
            "a": (-1, 0),
            "d": (1, 0)
        }.items():

            root.bind(
                key,
                lambda event, d=direction: self.change_direction(*d)
            )

        root.bind("<space>", lambda event: self.start_game())

        root.protocol("WM_DELETE_WINDOW", self.close_game)

    def build_interface(self):

        outer = tk.Frame(self.root, bg=BG, padx=18, pady=16)
        outer.pack()

        header = tk.Frame(outer, bg=BG)
        header.pack(fill="x", pady=(0, 12))

        tk.Label(
            header,
            text="SNAKE BYTE",
            font=("Segoe UI", 23, "bold"),
            fg=TEXT,
            bg=BG
        ).pack(side="left")

        tk.Label(
            header,
            text="A DATA STRUCTURES GAME",
            font=("Segoe UI", 9, "bold"),
            fg=ACCENT,
            bg=BG
        ).pack(side="right", pady=(10, 0))

        content = tk.Frame(outer, bg=BG)
        content.pack()

        game_area = tk.Frame(content, bg=PANEL, padx=8, pady=8)
        game_area.pack(side="left")

        self.canvas = tk.Canvas(
            game_area,
            width=WIDTH,
            height=HEIGHT,
            bg=BG,
            highlightthickness=0
        )
        self.canvas.pack()

        side = tk.Frame(
            content,
            bg=PANEL,
            width=205,
            padx=15,
            pady=14
        )

        side.pack(side="left", fill="y", padx=(12, 0))
        side.pack_propagate(False)

        tk.Label(
            side,
            text="CURRENT SCORE",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w")

        self.score_label = tk.Label(
            side,
            text="0",
            bg=PANEL,
            fg=ACCENT,
            font=("Segoe UI", 30, "bold")
        )

        self.score_label.pack(anchor="w", pady=(0, 14))

        tk.Label(
            side,
            text="BEST SCORE",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w")

        self.best_label = tk.Label(
            side,
            text="0",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 20, "bold")
        )

        self.best_label.pack(anchor="w", pady=(0, 16))

        tk.Frame(
            side,
            bg="#304552",
            height=1
        ).pack(fill="x", pady=5)

        tk.Label(
            side,
            text="LEADERBOARD",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 11, "bold")
        ).pack(anchor="w", pady=(8, 7))

        self.leaderboard_label = tk.Label(
            side,
            text="No scores yet",
            bg=PANEL,
            fg=MUTED,
            font=("Consolas", 10),
            justify="left",
            anchor="nw"
        )

        self.leaderboard_label.pack(anchor="w", fill="x")

        tk.Frame(
            side,
            bg="#304552",
            height=1
        ).pack(fill="x", pady=12)

        self.start_button = tk.Button(
            side,
            text="START GAME",
            command=self.start_game,
            bg=ACCENT,
            fg="#07130B",
            activebackground="#65E989",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            pady=9
        )

        self.start_button.pack(fill="x")

        tk.Button(
            side,
            text="RESTART",
            command=self.restart_game,
            bg="#304552",
            fg=TEXT,
            activebackground="#3d5969",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
            pady=8
        ).pack(fill="x", pady=(8, 0))

        tk.Label(
            side,
            text="CONTROLS",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(18, 6))

        tk.Label(
            side,
            text="Arrow keys / WASD\nSpace = Start",
            bg=PANEL,
            fg=MUTED,
            justify="left",
            font=("Segoe UI", 9)
        ).pack(anchor="w")

        tk.Label(
            outer,
            text="Eat the red food • Don't hit the wall or your own body",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 9)
        ).pack(pady=(10, 0))

    def place_food(self):

        free = [
            (x, y)
            for x in range(COLS)
            for y in range(ROWS)
            if (x, y) not in self.snake
        ]

        self.food = random.choice(free) if free else None

    def change_direction(self, dx, dy):

        if (dx, dy) != (-self.direction[0], -self.direction[1]):
            self.next_direction = (dx, dy)

    def start_game(self):

        if self.running:
            return

        if self.game_over:
            self.reset_state()

        self.running = True
        self.game_over = False

        self.start_button.config(
            text="GAME RUNNING",
            state="disabled"
        )

        self.tick()

    def reset_state(self):

        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        self.direction = self.next_direction = (1, 0)

        self.snake = [
            (10, 10),
            (9, 10),
            (8, 10)
        ]

        self.score = 0
        self.speed = START_SPEED

        self.score_label.config(text="0")

        self.place_food()
        self.draw()

    def restart_game(self):

        self.running = False
        self.game_over = False

        self.reset_state()

        self.start_button.config(
            text="START GAME",
            state="normal"
        )

        self.start_game()

    def tick(self):

        if not self.running:
            return

        self.direction = self.next_direction

        hx, hy = self.snake[0]
        dx, dy = self.direction

        new_head = (hx + dx, hy + dy)

        if not (
            0 <= new_head[0] < COLS
            and 0 <= new_head[1] < ROWS
        ):
            self.end_game()
            return

        growing = new_head == self.food

        body = self.snake if growing else self.snake[:-1]

        candidate = [new_head] + body

        points = [
            f"{x},{y}"
            for x, y in candidate
        ]

        # Collision is checked using the C++ linked list.
        if backend_call("check", *points) == "1":
            self.end_game()
            return

        self.snake.insert(0, new_head)

        if growing:

            self.score += 10

            self.score_label.config(text=str(self.score))

            self.speed = max(
                65,
                START_SPEED - (self.score // 50) * 5
            )

            self.place_food()

            if self.food is None:
                self.end_game()
                return

        else:
            self.snake.pop()

        self.draw()

        self.after_id = self.root.after(
            self.speed,
            self.tick
        )

    def end_game(self):

        self.running = False
        self.game_over = True
        self.after_id = None

        self.start_button.config(
            text="PLAY AGAIN",
            state="normal"
        )

        self.update_leaderboard(
            backend_call("addscore", self.score)
        )

        self.draw()

        self.canvas.create_rectangle(
            105, 145, WIDTH - 105, 255,
            fill="#172631",
            outline=ACCENT,
            width=2
        )

        self.canvas.create_text(
            WIDTH // 2, 178,
            text="GAME OVER",
            fill=FOOD_COLOR,
            font=("Segoe UI", 24, "bold")
        )

        self.canvas.create_text(
            WIDTH // 2, 215,
            text=f"Your score: {self.score}",
            fill=TEXT,
            font=("Segoe UI", 13, "bold")
        )

        self.canvas.create_text(
            WIDTH // 2, 239,
            text="Press START GAME to play again",
            fill=MUTED,
            font=("Segoe UI", 9)
        )

    def refresh_leaderboard(self):

        self.update_leaderboard(
            backend_call("scores")
        )

    def update_leaderboard(self, text):

        scores = [
            int(v)
            for v in text.split(",")
            if v.strip()
        ]

        self.best_label.config(
            text=str(max(scores)) if scores else "0"
        )

        display = (
            "No scores yet"
            if not scores
            else "\n".join(
                f"{i + 1:>2}.  {score}"
                for i, score in enumerate(scores[:7])
            )
        )

        self.leaderboard_label.config(text=display)

    def draw(self):

        self.canvas.delete("all")

        for x in range(0, WIDTH, CELL):
            self.canvas.create_line(
                x, 0, x, HEIGHT,
                fill=GRID
            )

        for y in range(0, HEIGHT, CELL):
            self.canvas.create_line(
                0, y, WIDTH, y,
                fill=GRID
            )

        if self.food is not None:

            fx, fy = self.food

            self.canvas.create_oval(
                fx * CELL + 3,
                fy * CELL + 3,
                (fx + 1) * CELL - 3,
                (fy + 1) * CELL - 3,
                fill=FOOD_COLOR,
                outline=""
            )

        for i, (x, y) in enumerate(self.snake):

            pad = 2

            self.canvas.create_rectangle(
                x * CELL + pad,
                y * CELL + pad,
                (x + 1) * CELL - pad,
                (y + 1) * CELL - pad,
                fill=SNAKE_HEAD if i == 0 else SNAKE_BODY,
                outline=""
            )

        if not self.running and not self.game_over:

            self.canvas.create_text(
                WIDTH // 2,
                HEIGHT // 2 - 12,
                text="READY?",
                fill=TEXT,
                font=("Segoe UI", 24, "bold")
            )

            self.canvas.create_text(
                WIDTH // 2,
                HEIGHT // 2 + 23,
                text="Press START GAME",
                fill=MUTED,
                font=("Segoe UI", 11)
            )

    def close_game(self):

        global BACKEND_PROCESS

        self.running = False

        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        if BACKEND_PROCESS is not None:

            if BACKEND_PROCESS.poll() is None:

                BACKEND_PROCESS.terminate()

                try:
                    BACKEND_PROCESS.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    BACKEND_PROCESS.kill()

            BACKEND_PROCESS = None

        self.root.destroy()


if __name__ == "__main__":

    app = tk.Tk()
    game = SnakeGame(app)
    app.mainloop()