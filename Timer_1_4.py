import tkinter as tk
from tkinter import messagebox
import time

class RetroStopwatchTimer:
    def __init__(self, root):
        self.root = root
        self.lang = "zh"  # "zh" 或 "en"
        self.running = False
        self.mode = "countup"  # "countup" (正數) 或 "countdown" (倒數)
        self.is_topmost = True

        # 時間計算變數 (單位：秒)
        self.start_time = 0.0
        self.elapsed_time = 0.0
        self.initial_duration = 0.0
        self.current_display_sec = 0.0

        # 多語言字典
        self.texts = {
            "zh": {
                "title": "經典計時器 (BY IT-Jackey)",
                "pin_on": "📌 頂置: 開",
                "pin_off": "📌 頂置: 關",
                "lang_btn": "EN",
                "set_time": "設定:",
                "apply": "套用",
                "mode_up": "正數 ▲",
                "mode_down": "倒數 ▼",
                "start": "開始",
                "pause": "暫停",
                "clear": "清除",
                "status_ready_up": "就緒 | 正數計時模式",
                "status_ready_down": "就緒 | 倒數計時模式",
                "status_running": "計時進行中...",
                "status_paused": "已暫停",
                "status_reset_up": "已歸零 | 正數計時模式",
                "status_reset_down": "已重置 | 倒數計時模式",
                "status_done": "時間到！",
                "err_title": "輸入錯誤",
                "err_msg": "請在時、分、秒欄位輸入有效的數字！",
                "warn_title": "提示",
                "warn_msg": "倒數計時模式請先設定大於 0 的時間！",
                "done_title": "時間到",
                "done_msg": "倒數計時結束！"
            },
            "en": {
                "title": "Always-on-Top Timer (BY IT-Jackey)",
                "pin_on": "📌 Pin: ON",
                "pin_off": "📌 Pin: OFF",
                "lang_btn": "中文",
                "set_time": "Time:",
                "apply": "Set",
                "mode_up": "Up ▲",
                "mode_down": "Down ▼",
                "start": "Start",
                "pause": "Pause",
                "clear": "Clear",
                "status_ready_up": "Ready | Count-Up Mode",
                "status_ready_down": "Ready | Countdown Mode",
                "status_running": "Running...",
                "status_paused": "Paused",
                "status_reset_up": "Reset | Count-Up Mode",
                "status_reset_down": "Reset | Countdown Mode",
                "status_done": "Time's Up!",
                "err_title": "Input Error",
                "err_msg": "Please enter valid numbers for H, M, S!",
                "warn_title": "Notice",
                "warn_msg": "Please set a time greater than 0 for countdown!",
                "done_title": "Time's Up",
                "done_msg": "Countdown finished!"
            }
        }

        self.root.title(self.t("title"))
        self.root.geometry("390x195")
        self.root.minsize(360, 160)
        self.root.resizable(True, True)
        self.root.configure(bg="#E6E6E6")
        self.root.attributes("-topmost", self.is_topmost)

        self._build_ui()
        self.update_display(0.0)

    def t(self, key):
        return self.texts[self.lang][key]

    def _build_ui(self):
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=0)
        self.root.rowconfigure(1, weight=1, minsize=44)
        self.root.rowconfigure(2, weight=0)
        self.root.rowconfigure(3, weight=0)

        # 1. 頂部深藍色功能橫幅（左側：時間設定與模式控制；右側：頂置與語系切換）
        top_bar = tk.Frame(self.root, bg="#1C4587", height=32)
        top_bar.grid(row=0, column=0, sticky="ew")
        top_bar.grid_propagate(False)

        # 左側：時間設定區（置於原「可頂置復刻版」位置）
        control_frame = tk.Frame(top_bar, bg="#1C4587")
        control_frame.pack(side="left", padx=(6, 2), pady=3)

        self.set_time_label = tk.Label(
            control_frame, text=self.t("set_time"),
            fg="white", bg="#1C4587", font=("Microsoft JhengHei", 8, "bold")
        )
        self.set_time_label.pack(side="left", padx=(0, 2))

        self.h_var = tk.StringVar(value="00")
        self.m_var = tk.StringVar(value="00")
        self.s_var = tk.StringVar(value="00")

        self._create_time_entry(control_frame, self.h_var).pack(side="left")
        tk.Label(control_frame, text=":", fg="white", bg="#1C4587", font=("Arial", 9, "bold")).pack(side="left")
        self._create_time_entry(control_frame, self.m_var).pack(side="left")
        tk.Label(control_frame, text=":", fg="white", bg="#1C4587", font=("Arial", 9, "bold")).pack(side="left")
        self._create_time_entry(control_frame, self.s_var).pack(side="left")

        self.set_btn = tk.Button(
            control_frame, text=self.t("apply"), bg="#D9D9D9", fg="black",
            font=("Microsoft JhengHei", 8, "bold"), relief="flat",
            cursor="hand2", command=self.apply_custom_time, padx=4, pady=0
        )
        self.set_btn.pack(side="left", padx=(4, 2))

        self.mode_btn = tk.Button(
            control_frame, text=self.t("mode_up"), bg="#6D9EEB", fg="white",
            font=("Microsoft JhengHei", 8, "bold"), relief="flat",
            cursor="hand2", command=self.toggle_mode, padx=4, pady=0
        )
        self.mode_btn.pack(side="left", padx=2)

        # 右側：語系與頂置按鈕
        self.lang_btn = tk.Button(
            top_bar, text=self.t("lang_btn"), bg="#4A86E8", fg="white",
            font=("Microsoft JhengHei", 8, "bold"), relief="flat",
            cursor="hand2", command=self.toggle_lang, width=4
        )
        self.lang_btn.pack(side="right", padx=(2, 6), pady=4)

        self.pin_btn = tk.Button(
            top_bar, text=self.t("pin_on"), bg="#F1C232", fg="black",
            font=("Microsoft JhengHei", 8, "bold"), relief="flat",
            cursor="hand2", command=self.toggle_topmost
        )
        self.pin_btn.pack(side="right", padx=2, pady=4)

        # 2. 可縮放的圓角數字顯示框 (取消毫秒，放大主計時)
        self.canvas = tk.Canvas(self.root, bg="#E6E6E6", highlightthickness=0)
        self.canvas.grid(row=1, column=0, sticky="nsew", padx=10, pady=(6, 2))
        self.canvas.bind("<Configure>", self._on_display_resize)

        # 3. 永遠保留的底部雙大按鈕 (Start/Pause 與 Clear)
        self.btn_canvas = tk.Canvas(self.root, height=48, bg="#E6E6E6", highlightthickness=0)
        self.btn_canvas.grid(row=2, column=0, sticky="ew", padx=10, pady=(2, 4))
        self.btn_canvas.bind("<Configure>", self._on_buttons_resize)

        # 4. 永遠保留的底部深藍色狀態列
        bottom_bar = tk.Frame(self.root, bg="#1C4587", height=22)
        bottom_bar.grid(row=3, column=0, sticky="ew")
        bottom_bar.grid_propagate(False)
        self.status_key = "status_ready_up"
        self.status_label = tk.Label(
            bottom_bar, text=self.t(self.status_key), fg="#A4C2F4", bg="#1C4587", font=("Microsoft JhengHei", 8)
        )
        self.status_label.pack(side="left", padx=8)

    def _create_time_entry(self, parent, var):
        return tk.Entry(parent, textvariable=var, width=3, justify="center", font=("Arial", 9, "bold"), bd=1)

    def _draw_rounded_rect(self, canvas, x1, y1, x2, y2, radius=20, **kwargs):
        r = min(radius, (x2 - x1) / 2, (y2 - y1) / 2)
        points = [
            x1+r, y1, x1+r, y1, x2-r, y1, x2-r, y1, x2, y1,
            x2, y1+r, x2, y1+r, x2, y2-r, x2, y2-r, x2, y2,
            x2-r, y2, x2-r, y2, x1+r, y2, x1+r, y2, x1, y2,
            x1, y2-r, x1, y2-r, x1, y1+r, x1, y1+r, x1, y1
        ]
        return canvas.create_polygon(points, **kwargs, smooth=True)

    def _on_display_resize(self, event):
        w, h = event.width, event.height
        if w < 10 or h < 10:
            return
        self.canvas.delete("all")
        pad = 4
        radius = max(10, min(28, h * 0.22))
        border_w = max(2, min(5, int(h * 0.04)))

        self._draw_rounded_rect(
            self.canvas, pad, pad, w - pad, h - pad,
            radius=radius, fill="#F3F5F8", outline="#222222", width=border_w
        )

        font_size = max(18, int(min((w - 28) / 5.1, (h - 12) * 0.82)))
        self.time_text = self.canvas.create_text(
            w / 2, h / 2, text=self._format_time(self.current_display_sec),
            fill="#222222", font=("Arial", font_size, "bold")
        )

    def _on_buttons_resize(self, event):
        w, h = event.width, event.height
        if w < 10 or h < 10:
            return
        self.btn_canvas.delete("all")
        gap = 12
        btn_w = max(40, (w - gap * 3) / 2)
        pad_y = 4
        radius = (h - pad_y * 2) / 2
        font_size = max(13, min(22, int(h * 0.42)))

        start_color = "#2B78E4" if self.running else "#4CAF50"
        start_label = self.t("pause") if self.running else self.t("start")

        x1_l, x2_l = gap, gap + btn_w
        self.start_btn_bg = self._draw_rounded_rect(
            self.btn_canvas, x1_l, pad_y, x2_l, h - pad_y,
            radius=radius, fill=start_color, outline="#111111", width=2
        )
        self.start_btn_txt = self.btn_canvas.create_text(
            (x1_l + x2_l) / 2, h / 2, text=start_label,
            fill="#111111", font=("Arial", font_size, "bold")
        )

        x1_r, x2_r = x2_l + gap, x2_l + gap + btn_w
        self.clear_btn_bg = self._draw_rounded_rect(
            self.btn_canvas, x1_r, pad_y, x2_r, h - pad_y,
            radius=radius, fill="#CC3311", outline="#111111", width=2
        )
        self.clear_btn_txt = self.btn_canvas.create_text(
            (x1_r + x2_r) / 2, h / 2, text=self.t("clear"),
            fill="#111111", font=("Arial", font_size, "bold")
        )

        for item in (self.start_btn_bg, self.start_btn_txt):
            self.btn_canvas.tag_bind(item, "<Button-1>", lambda e: self.toggle_start_pause())
        for item in (self.clear_btn_bg, self.clear_btn_txt):
            self.btn_canvas.tag_bind(item, "<Button-1>", lambda e: self.clear_timer())

    def toggle_lang(self):
        self.lang = "en" if self.lang == "zh" else "zh"
        self.root.title(self.t("title"))
        self.lang_btn.config(text=self.t("lang_btn"))
        self.pin_btn.config(text=self.t("pin_on") if self.is_topmost else self.t("pin_off"))
        self.set_time_label.config(text=self.t("set_time"))
        self.set_btn.config(text=self.t("apply"))
        self.mode_btn.config(text=self.t("mode_up") if self.mode == "countup" else self.t("mode_down"))
        self.status_label.config(text=self.t(self.status_key))
        if hasattr(self, "start_btn_txt"):
            self.btn_canvas.itemconfig(self.start_btn_txt, text=self.t("pause") if self.running else self.t("start"))
            self.btn_canvas.itemconfig(self.clear_btn_txt, text=self.t("clear"))

    def toggle_topmost(self):
        self.is_topmost = not self.is_topmost
        self.root.attributes("-topmost", self.is_topmost)
        if self.is_topmost:
            self.pin_btn.config(text=self.t("pin_on"), bg="#F1C232", fg="black")
        else:
            self.pin_btn.config(text=self.t("pin_off"), bg="#CCCCCC", fg="#555555")

    def toggle_mode(self):
        if self.running:
            self.toggle_start_pause()
        self.mode = "countdown" if self.mode == "countup" else "countup"
        if self.mode == "countdown":
            self.mode_btn.config(text=self.t("mode_down"), bg="#E06666")
            self.set_status("status_ready_down")
        else:
            self.mode_btn.config(text=self.t("mode_up"), bg="#6D9EEB")
            self.set_status("status_ready_up")
        self.apply_custom_time()

    def set_status(self, key):
        self.status_key = key
        self.status_label.config(text=self.t(key))

    def get_input_seconds(self):
        try:
            h = max(0, int(self.h_var.get() or 0))
            m = max(0, int(self.m_var.get() or 0))
            s = max(0, int(self.s_var.get() or 0))
            return h * 3600 + m * 60 + s
        except ValueError:
            messagebox.showerror(self.t("err_title"), self.t("err_msg"))
            return 0

    def apply_custom_time(self):
        if self.running:
            self.toggle_start_pause()
        total_sec = self.get_input_seconds()
        self.initial_duration = float(total_sec)
        self.elapsed_time = 0.0
        self.update_display(self.initial_duration)

    def toggle_start_pause(self):
        if not self.running:
            if self.mode == "countdown" and (self.initial_duration - self.elapsed_time) <= 0:
                total_sec = self.get_input_seconds()
                if total_sec <= 0:
                    messagebox.showwarning(self.t("warn_title"), self.t("warn_msg"))
                    return
                self.initial_duration = float(total_sec)
                self.elapsed_time = 0.0

            self.start_time = time.perf_counter() - self.elapsed_time
            self.running = True
            if hasattr(self, "start_btn_bg"):
                self.btn_canvas.itemconfig(self.start_btn_bg, fill="#2B78E4")
                self.btn_canvas.itemconfig(self.start_btn_txt, text=self.t("pause"))
            self.set_status("status_running")
            self._tick()
        else:
            self.running = False
            self.elapsed_time = time.perf_counter() - self.start_time
            if hasattr(self, "start_btn_bg"):
                self.btn_canvas.itemconfig(self.start_btn_bg, fill="#4CAF50")
                self.btn_canvas.itemconfig(self.start_btn_txt, text=self.t("start"))
            self.set_status("status_paused")

    def clear_timer(self):
        self.running = False
        self.elapsed_time = 0.0
        if hasattr(self, "start_btn_bg"):
            self.btn_canvas.itemconfig(self.start_btn_bg, fill="#4CAF50")
            self.btn_canvas.itemconfig(self.start_btn_txt, text=self.t("start"))

        if self.mode == "countdown":
            self.update_display(self.initial_duration)
            self.set_status("status_reset_down")
        else:
            self.initial_duration = 0.0
            self.h_var.set("00")
            self.m_var.set("00")
            self.s_var.set("00")
            self.update_display(0.0)
            self.set_status("status_reset_up")

    def _tick(self):
        if not self.running:
            return

        self.elapsed_time = time.perf_counter() - self.start_time

        if self.mode == "countup":
            current_display = self.initial_duration + self.elapsed_time
            self.update_display(current_display)
        else:
            remaining = self.initial_duration - self.elapsed_time
            if remaining <= 0:
                self.running = False
                self.update_display(0.0)
                if hasattr(self, "start_btn_bg"):
                    self.btn_canvas.itemconfig(self.start_btn_bg, fill="#4CAF50")
                    self.btn_canvas.itemconfig(self.start_btn_txt, text=self.t("start"))
                self.set_status("status_done")
                self.root.bell()
                messagebox.showinfo(self.t("done_title"), self.t("done_msg"))
                return
            self.update_display(remaining)

        self.root.after(100, self._tick)

    def _format_time(self, total_seconds):
        total_seconds = max(0, int(total_seconds))
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    def update_display(self, total_seconds):
        self.current_display_sec = max(0.0, total_seconds)
        if hasattr(self, "time_text"):
            self.canvas.itemconfig(self.time_text, text=self._format_time(self.current_display_sec))

if __name__ == "__main__":
    root = tk.Tk()
    app = RetroStopwatchTimer(root)
    root.mainloop()