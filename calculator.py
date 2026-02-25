import tkinter as tk

class IOSCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("hann")
        self.root.geometry("420x620")
        self.root.resizable(False, False)
        self.root.configure(bg="black")

        self.total = 0
        self.current = ""
        self.operator = ""
        self.reset_next = False
        self.lyrics_stopped = False
        self.pending_after_ids = []
        self.emoticon_animation_id = None

        self.display = tk.Label(
            root,
            text="0",
            anchor='e',
            justify="right",
            font=("Helvetica", 26),
            bg="black",
            fg="white",
            padx=24,
            wraplength=340,
            height=3,
            width=18
        )
        self.display.grid(row=0, column=0, columnspan=4, sticky="nsew")
        self.display.grid_propagate(False)

        self.emoticon = tk.Label(
            root,
            text="😢",
            font=("Helvetica", 20),
            bg="black",
            fg="white"
        )
        self.emoticon.place(x=20, y=40)

        self.create_buttons()

        self.root.rowconfigure(0, weight=0, minsize=120)
        for i in range(1, 6):
            self.root.rowconfigure(i, weight=1)
        for i in range(4):
            self.root.columnconfigure(i, weight=1)

        for child in self.root.winfo_children():
            if isinstance(child, tk.Button):
                child.configure(pady=10)

    def create_buttons(self):
        buttons = [
            ["AC", "+/-", "%", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["0", ".", "="]
        ]

        for r, row in enumerate(buttons, start=1):
            for c, key in enumerate(row):
                if key == "0":
                    btn = tk.Button(
                        self.root, text=key, font=("Helvetica", 24),
                        bg="#333333", fg="white", bd=0,
                        command=lambda x=key: self.button_press(x)
                    )
                    btn.grid(row=r, column=0, columnspan=2, sticky="nsew", padx=1, pady=1)
                elif key == "." and len(row) == 3:
                    btn = tk.Button(
                        self.root, text=key, font=("Helvetica", 24),
                        bg="#333333", fg="white", bd=0,
                        command=lambda x=key: self.button_press(x)
                    )
                    btn.grid(row=r, column=2, sticky="nsew", padx=1, pady=1)
                elif key == "=" and len(row) == 3:
                    btn = tk.Button(
                        self.root, text=key, font=("Helvetica", 24),
                        bg="#FF9500", fg="white", bd=0,
                        command=lambda x=key: self.button_press(x)
                    )
                    btn.grid(row=r, column=3, sticky="nsew", padx=1, pady=1)
                else:
                    btn = tk.Button(
                        self.root, text=key, font=("Helvetica", 24),
                        bg=self.get_color(key), fg="white", bd=0,
                        command=lambda x=key: self.button_press(x)
                    )
                    btn.grid(row=r, column=c, sticky="nsew", padx=1, pady=1)

    def get_color(self, key):
        if key in ["+", "-", "×", "÷", "="]:
            return "#FF9500"
        elif key in ["AC", "+/-", "%"]:
            return "#A5A5A5"
        else:
            return "#333333"

    def button_press(self, key):
        if key == "AC":
            self.total = 0
            self.current = ""
            self.operator = ""
            self.reset_next = False
            self.current_line = 0
            self.lyrics_stopped = True
            
            for after_id in self.pending_after_ids:
                self.root.after_cancel(after_id)
            self.pending_after_ids.clear()
            
            if self.emoticon_animation_id:
                self.root.after_cancel(self.emoticon_animation_id)
                self.emoticon_animation_id = None
            self.emoticon.config(text="😢")
            
            self.update_display("0")

        elif key in "+-×÷":
            if self.current:
                self.total = float(self.current)
                self.operator = key
                self.reset_next = True

        elif key == "=": 
            self.lyrics_stopped = False 
            self.lyrics = [
                ("All I'm asking,", 1.7),
                ("", 0.3), 
                ("could it possibly be you and me?", 2.4),
                ("", 1.4),
                ("So, if you'd still go,", 3.0),
                ("", 0.5),
                ("I'll understand.......", 3.5),
                ("", 1.0),
                ("Would you give me something just to hold on to?", 3.0),
                ("", 0.5),
                ("And if you'll stay, ",3.2),
                ("I'll hold your hand.....", 2.0),
                ("", 2.0),
                ("'Cause I'm truly, madly, crazily in love with...", 3.5),
            ]
            self.current_line = 0
            self.start_emoticon_animation()
            self.show_lyrics_with_timing()

        elif key == "+/-":
            if self.current:
                if self.current.startswith("-"):
                    self.current = self.current[1:]
                else:
                    self.current = "-" + self.current
                self.display.config(text=self.current)

        elif key == "%":
            if self.current:
                self.current = str(float(self.current) / 100)
                self.display.config(text=self.format_number(self.current))

        else:  
            if self.reset_next:
                self.current = ""
                self.reset_next = False

            if key == "." and "." in self.current:
                return

            self.current += key
            self.display.config(text=self.current)

    def show_lyrics_with_timing(self):
        if self.lyrics_stopped:
            return
            
        if self.current_line < len(self.lyrics):
            entry = self.lyrics[self.current_line]
            if isinstance(entry, list):
                def run_segments(segments):
                    if self.lyrics_stopped:
                        return
                    if not segments:
                        self.current_line += 1
                        self.show_lyrics_with_timing()
                        return

                    text, seconds = segments[0]
                    duration_ms = int(seconds * 1000)

                    def on_done():
                        run_segments(segments[1:])

                    self.animate_text(text, duration_ms, on_done)

                run_segments(entry)
            else:
                line, seconds = entry
                duration_ms = int(seconds * 1000)

                def after_line():
                    if self.lyrics_stopped:
                        return
                    self.current_line += 1
                    self.show_lyrics_with_timing()

                self.animate_text(line, duration_ms, after_line)
        else:
            self.reset_next = True
            self.current = ""
            self.operator = ""
            self.total = 0
            
            if self.emoticon_animation_id:
                self.root.after_cancel(self.emoticon_animation_id)
                self.emoticon_animation_id = None
            self.emoticon.config(text="😢")

    def start_emoticon_animation(self):
        emoticons = ["😢", "😭", "😿", "💔", "😥", "😓"]
        self.emoticon_index = 0
        self.animate_emoticon(emoticons)

    def animate_emoticon(self, emoticons):
        if self.lyrics_stopped:
            return
            
        current_emoticon = emoticons[self.emoticon_index]
        self.emoticon.config(text=current_emoticon)
        
        self.emoticon_index = (self.emoticon_index + 1) % len(emoticons)
        self.emoticon_animation_id = self.root.after(600, lambda: self.animate_emoticon(emoticons))

    def animate_text(self, text: str, duration_ms: int, on_finished=None):
        if self.lyrics_stopped:
            return
            
        if not text:
            if on_finished:
                after_id = self.root.after(duration_ms, on_finished)
                self.pending_after_ids.append(after_id)
            return

        interval = max(1, duration_ms // len(text))
        index = 0

        def step():
            nonlocal index
            if self.lyrics_stopped:
                return
            if index < len(text):
                self.update_display(text[: index + 1])
                index += 1
                after_id = self.root.after(interval, step)
                self.pending_after_ids.append(after_id)
            else:
                if on_finished:
                    on_finished()

        step()

    def format_number(self, num_str):
        num = float(num_str)
        return str(int(num)) if num == int(num) else str(round(num, 8))

    def update_display(self, text: str):
        self.display.config(text=text)


if __name__ == "__main__":
    root = tk.Tk()
    app = IOSCalculator(root)
    root.mainloop()
