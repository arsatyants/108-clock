import tkinter as tk
import math
import time
from datetime import datetime
from fractions import Fraction

# Time base: 1 real second = 243/50 = 4.86 custom seconds
# Custom day: 36 h * 108 m * 108 s = 419904 custom seconds
# Earth day: 86400 real seconds
RATIO = Fraction(243, 50)
CUSTOM_DAY = 36 * 108 * 108
CUSTOM_HOUR = 108 * 108
CUSTOM_MIN = 108


def custom_time_from_real(elapsed_real):
    """Return (hour, minute, second, sub) in custom time."""
    total_custom = Fraction(elapsed_real).limit_denominator(1_000_000) * RATIO
    total = int(total_custom)
    sub = float(total_custom - total)
    day_sec = total % CUSTOM_DAY
    h = day_sec // CUSTOM_HOUR
    rem = day_sec % CUSTOM_HOUR
    m = rem // CUSTOM_MIN
    s = rem % CUSTOM_MIN
    return h, m, s, sub


class ClockApp:
    def __init__(self, root):
        self.root = root
        self.w = self.h = 600
        root.title("36/108/108 Clock")
        root.configure(bg="black")

        # Center on screen.
        root.update_idletasks()
        sw = root.winfo_screenwidth()
        sh = root.winfo_screenheight()
        x = (sw - self.w) // 2
        y = (sh - self.h) // 2
        root.geometry(f"{self.w}x{self.h}+{x}+{y}")
        # Raise to top after the window is mapped.
        root.after(100, lambda: root.attributes("-topmost", True))

        self.canvas = tk.Canvas(root, width=self.w, height=self.h, bg="black", highlightthickness=0)
        self.canvas.pack()
        self.cx = self.w // 2
        self.cy = self.h // 2
        self.radius = 260

        self.draw_face()
        self.hands = {
            "hour": self.canvas.create_line(0, 0, 0, 0, fill="#ff00ff", width=6, capstyle=tk.ROUND),
            "minute": self.canvas.create_line(0, 0, 0, 0, fill="#00ffcc", width=4, capstyle=tk.ROUND),
            "second": self.canvas.create_line(0, 0, 0, 0, fill="#ffff00", width=2, capstyle=tk.ROUND),
        }
        self.center_dot = self.canvas.create_oval(0, 0, 0, 0, fill="white")
        self.digital_text = self.canvas.create_text(
            self.cx, self.cy + self.radius - 50,
            text="", fill="white", font=("Consolas", 24, "bold")
        )
        self.ratio_text = self.canvas.create_text(
            self.cx, self.cy + self.radius - 25,
            text=f"real ×{float(RATIO):.2f}", fill="#888888", font=("Consolas", 12)
        )

        self.tick()

    def draw_face(self):
        r = self.radius
        # Outer ring
        self.canvas.create_oval(
            self.cx - r, self.cy - r,
            self.cx + r, self.cy + r,
            outline="#00ffcc", width=3
        )
        # Hour ticks (18 hours visible, like 12-hour analog)
        for i in range(18):
            angle = math.radians(i * 20 - 90)  # 360/18 = 20 degrees
            inner = r - 25 if i % 3 == 0 else r - 15
            outer = r - 5
            x1 = self.cx + inner * math.cos(angle)
            y1 = self.cy + inner * math.sin(angle)
            x2 = self.cx + outer * math.cos(angle)
            y2 = self.cy + outer * math.sin(angle)
            width = 3 if i % 3 == 0 else 1
            color = "#ff00ff" if i % 3 == 0 else "#00ffcc"
            self.canvas.create_line(x1, y1, x2, y2, fill=color, width=width)
            if i % 3 == 0:
                label_r = r - 42
                lx = self.cx + label_r * math.cos(angle)
                ly = self.cy + label_r * math.sin(angle)
                self.canvas.create_text(lx, ly, text=str(i), fill="white", font=("Consolas", 14, "bold"))

        # Minute/second minor ring markers (108 units)
        for i in range(108):
            if i % 9 == 0:
                continue
            angle = math.radians(i * (360 / 108) - 90)
            inner = r - 10
            outer = r - 5
            x1 = self.cx + inner * math.cos(angle)
            y1 = self.cy + inner * math.sin(angle)
            x2 = self.cx + outer * math.cos(angle)
            y2 = self.cy + outer * math.sin(angle)
            self.canvas.create_line(x1, y1, x2, y2, fill="#004444", width=1)

    def update_hand(self, name, value, max_value, length):
        angle = math.radians((value / max_value) * 360 - 90)
        x = self.cx + length * math.cos(angle)
        y = self.cy + length * math.sin(angle)
        self.canvas.coords(self.hands[name], self.cx, self.cy, x, y)

    def tick(self):
        # Local time-of-day with fractional seconds for smooth motion.
        now = datetime.now()
        midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
        elapsed = (now - midnight).total_seconds()

        h, m, s, sub = custom_time_from_real(elapsed)

        # Hour hand: 18-hour dial (two rotations per custom day)
        self.update_hand("hour", h % 18 + (m + (s + sub) / CUSTOM_MIN) / CUSTOM_MIN, 18, self.radius - 70)
        # Minute hand: 108-minute dial
        self.update_hand("minute", m + (s + sub) / CUSTOM_MIN, CUSTOM_MIN, self.radius - 40)
        # Second hand: 108-second dial
        self.update_hand("second", s + sub, CUSTOM_MIN, self.radius - 20)

        # Center dot
        self.canvas.coords(self.center_dot, self.cx - 8, self.cy - 8, self.cx + 8, self.cy + 8)

        # Digital readout
        frac = int(sub * 1000)
        text = f"{h:02d}:{m:02d}:{s:02d}.{frac:03d}"
        self.canvas.itemconfig(self.digital_text, text=text)

        self.root.after(16, self.tick)  # ~60 fps


if __name__ == "__main__":
    root = tk.Tk()
    app = ClockApp(root)
    root.mainloop()
