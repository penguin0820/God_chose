import tkinter as tk
from tkinter import font as tkfont, messagebox

from dice_game import roll_d20, spin_wheel, check_condition, random_int

BG_COLOR = "#1e1e2e"
PANEL_COLOR = "#2a2a3d"
TEXT_COLOR = "#f0f0f0"
DIM_TEXT_COLOR = "#9a9ab0"
ACCENT_COLOR = "#7aa2f7"
SUCCESS_COLOR = "#4caf50"
FAIL_COLOR = "#e05252"


class DiceGameGUI:
    def __init__(self, root):
        self.root = root
        root.title("骰子連鎖產生器")
        root.configure(bg=BG_COLOR)
        root.resizable(False, False)

        self.round_num = 1
        self.current_n = None
        self.current_direction = None
        self.current_behavior_a = None
        self.current_behavior_b = None

        title_font = tkfont.Font(family="Microsoft JhengHei", size=18, weight="bold")
        label_font = tkfont.Font(family="Microsoft JhengHei", size="11", weight="bold")
        value_font = tkfont.Font(family="Microsoft JhengHei", size=12, weight="bold")
        result_font = tkfont.Font(family="Microsoft JhengHei", size=13, weight="bold")

        tk.Label(
            root, text="骰子連鎖產生器", bg=BG_COLOR, fg=ACCENT_COLOR, font=title_font
        ).pack(pady=(15, 10))

        # 行為輸入區
        input_frame = tk.Frame(root, bg=BG_COLOR)
        input_frame.pack(padx=20, pady=(0, 10), fill="x")

        tk.Label(
            input_frame, text="輸入你的行為清單（一行一個）：", bg=BG_COLOR,
            fg=TEXT_COLOR, font=label_font
        ).pack(anchor="w")

        self.behavior_input = tk.Text(
            input_frame, height=6, width=48, bg="#111119", fg="#c0c0d0",
            font=("Consolas", 11), wrap="word", insertbackground=TEXT_COLOR,
            relief="flat", padx=8, pady=8
        )
        self.behavior_input.pack(pady=(5, 0), fill="x")

        # 手動設定 N
        manual_n_frame = tk.Frame(root, bg=BG_COLOR)
        manual_n_frame.pack(padx=20, pady=(10, 0), fill="x")

        tk.Label(
            manual_n_frame, text="手動設定 N（留空 = 隨機骰 1-20）：", bg=BG_COLOR,
            fg=DIM_TEXT_COLOR, font=("Microsoft JhengHei", 10)
        ).pack(side="left")

        self.manual_n_entry = tk.Entry(
            manual_n_frame, width=6, bg="#111119", fg=TEXT_COLOR,
            font=("Consolas", 11), insertbackground=TEXT_COLOR, relief="flat"
        )
        self.manual_n_entry.pack(side="left", padx=(8, 0), ipady=3)

        # 步驟按鈕
        btn_frame = tk.Frame(root, bg=BG_COLOR)
        btn_frame.pack(pady=15)

        self.btn1 = tk.Button(
            btn_frame, text="① 擲出 N", command=self.roll_n,
            font=("Microsoft JhengHei", 11, "bold"), bg=ACCENT_COLOR, fg="white",
            activebackground="#5c82d6", relief="flat", padx=12, pady=8, cursor="hand2"
        )
        self.btn1.grid(row=0, column=0, padx=6)

        self.btn2 = tk.Button(
            btn_frame, text="② 擲出條件", command=self.roll_direction,
            font=("Microsoft JhengHei", 11, "bold"), bg=ACCENT_COLOR, fg="white",
            activebackground="#5c82d6", relief="flat", padx=12, pady=8, cursor="hand2",
            state="disabled"
        )
        self.btn2.grid(row=0, column=1, padx=6)

        self.btn3 = tk.Button(
            btn_frame, text="③ 擲出行為", command=self.roll_behavior,
            font=("Microsoft JhengHei", 11, "bold"), bg=ACCENT_COLOR, fg="white",
            activebackground="#5c82d6", relief="flat", padx=12, pady=8, cursor="hand2",
            state="disabled"
        )
        self.btn3.grid(row=0, column=2, padx=6)

        self.btn4 = tk.Button(
            btn_frame, text="④ 擲出最終結果", command=self.roll_result,
            font=("Microsoft JhengHei", 11, "bold"), bg=ACCENT_COLOR, fg="white",
            activebackground="#5c82d6", relief="flat", padx=12, pady=8, cursor="hand2",
            state="disabled"
        )
        self.btn4.grid(row=0, column=3, padx=6)

        # 目前步驟數值顯示
        values_frame = tk.Frame(root, bg=PANEL_COLOR)
        values_frame.pack(padx=20, pady=(0, 10), fill="x")

        self.round_label = tk.Label(
            values_frame, text=f"第 {self.round_num} 輪", bg=PANEL_COLOR,
            fg=DIM_TEXT_COLOR, font=("Microsoft JhengHei", 10)
        )
        self.round_label.pack(anchor="w", padx=12, pady=(8, 0))

        self.n_label = tk.Label(
            values_frame, text="N：--", bg=PANEL_COLOR, fg=TEXT_COLOR, font=value_font
        )
        self.n_label.pack(anchor="w", padx=12, pady=2)

        self.direction_label = tk.Label(
            values_frame, text="條件：--", bg=PANEL_COLOR, fg=TEXT_COLOR, font=value_font
        )
        self.direction_label.pack(anchor="w", padx=12, pady=2)

        self.behavior_a_label = tk.Label(
            values_frame, text="條件成立時：--", bg=PANEL_COLOR, fg=TEXT_COLOR, font=value_font
        )
        self.behavior_a_label.pack(anchor="w", padx=12, pady=2)

        self.behavior_b_label = tk.Label(
            values_frame, text="條件不成立時：--", bg=PANEL_COLOR, fg=TEXT_COLOR, font=value_font
        )
        self.behavior_b_label.pack(anchor="w", padx=12, pady=(2, 8))

        # 最終結果
        self.result_label = tk.Label(
            root, text="按下①開始這一輪", bg=BG_COLOR, fg=TEXT_COLOR,
            font=result_font, wraplength=460, justify="center"
        )
        self.result_label.pack(pady=(5, 10))

        # 歷史紀錄
        log_frame = tk.Frame(root, bg=BG_COLOR)
        log_frame.pack(padx=20, pady=(0, 15), fill="both")

        scrollbar = tk.Scrollbar(log_frame)
        scrollbar.pack(side="right", fill="y")

        self.log_box = tk.Text(
            log_frame, height=10, width=52, bg="#111119", fg="#c0c0d0",
            font=("Consolas", 10), wrap="word", state="disabled",
            yscrollcommand=scrollbar.set, relief="flat", padx=8, pady=8
        )
        self.log_box.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.log_box.yview)

        self.log("=== 骰子連鎖產生器 ===")

    def log(self, message):
        self.log_box.config(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def get_behaviors(self):
        raw = self.behavior_input.get("1.0", "end")
        return [line.strip() for line in raw.splitlines() if line.strip()]

    def roll_n(self):
        manual_text = self.manual_n_entry.get().strip()
        manual_n = None
        if manual_text:
            if not manual_text.isdigit() or not (1 <= int(manual_text) <= 20):
                messagebox.showwarning("N 超出範圍", "手動設定的 N 必須是 1 到 20 之間的整數。")
                return
            manual_n = int(manual_text)

        self.current_direction = None
        self.current_behavior_a = None
        self.current_behavior_b = None

        self.direction_label.config(text="條件：--")
        self.behavior_a_label.config(text="條件成立時：--")
        self.behavior_b_label.config(text="條件不成立時：--")
        self.result_label.config(text="按下②擲出條件", fg=TEXT_COLOR)

        self.log(f"\n--- 第 {self.round_num} 輪 ---")

        if manual_n is not None:
            self.current_n = manual_n
            self.log(f"第一步 → 手動設定 N = {self.current_n}")
        else:
            self.current_n, n_source = roll_d20()
            self.log(f"第一步 → D20 骰出 N = {self.current_n}（來源：{n_source}）")

        self.n_label.config(text=f"N：{self.current_n}")

        self.btn2.config(state="normal")
        self.btn3.config(state="disabled")
        self.btn4.config(state="disabled")

    def roll_direction(self):
        self.current_direction, direction_source = spin_wheel()
        self.direction_label.config(text=f"條件：{self.current_direction}")
        self.log(f"第二步 → 轉盤結果：{self.current_direction}（來源：{direction_source}）")

        self.btn3.config(state="normal")
        self.btn4.config(state="disabled")

    def roll_behavior(self):
        behaviors = self.get_behaviors()
        if not behaviors:
            messagebox.showwarning("缺少行為", "請先在上方輸入至少一個行為（一行一個）。")
            return

        index_a, source_a = random_int(0, len(behaviors) - 1)
        if len(behaviors) > 1:
            raw_b, source_b = random_int(0, len(behaviors) - 2)
            index_b = raw_b if raw_b < index_a else raw_b + 1
        else:
            index_b, source_b = index_a, source_a

        self.current_behavior_a = behaviors[index_a]
        self.current_behavior_b = behaviors[index_b]
        self.behavior_a_label.config(text=f"條件成立時：{self.current_behavior_a}")
        self.behavior_b_label.config(text=f"條件不成立時：{self.current_behavior_b}")

        self.log(
            f"第三步 → 擲出行為：條件成立→「{self.current_behavior_a}」（來源：{source_a}）／"
            f"條件不成立→「{self.current_behavior_b}」（來源：{source_b}）"
        )
        if len(behaviors) == 1:
            self.log("（行為清單只有一項，成立/不成立會執行同一個行為，建議輸入至少兩項）")

        self.result_label.config(text="按下④擲出最終結果", fg=TEXT_COLOR)
        self.btn4.config(state="normal")

    def roll_result(self):
        new_roll, roll_source = roll_d20()
        triggered = check_condition(new_roll, self.current_n, self.current_direction)
        self.log(f"擲出新骰子：{new_roll}（來源：{roll_source}）")

        if triggered:
            result_text = (
                f"條件成立！新骰子擲出 {new_roll}（符合 {self.current_n} "
                f"{self.current_direction}）\n → 執行行為：「{self.current_behavior_a}」"
            )
            self.result_label.config(text=result_text, fg=SUCCESS_COLOR)
        else:
            result_text = (
                f"條件不成立。新骰子擲出 {new_roll}（不符合 {self.current_n} "
                f"{self.current_direction}）\n → 改執行行為：「{self.current_behavior_b}」"
            )
            self.result_label.config(text=result_text, fg=FAIL_COLOR)

        self.log(result_text.replace("\n", " "))

        self.round_num += 1
        self.round_label.config(text=f"第 {self.round_num} 輪")
        self.btn2.config(state="disabled")
        self.btn3.config(state="disabled")
        self.btn4.config(state="disabled")


def main():
    root = tk.Tk()
    DiceGameGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
