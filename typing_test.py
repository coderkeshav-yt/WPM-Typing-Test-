import tkinter as tk
from tkinter import messagebox
import time
import random

# --- UI Constants ---
BACKGROUND_COLOR = "#1e272e"
TEXT_COLOR = "#d2dae2"
INPUT_BG_COLOR = "#485460"
HIGHLIGHT_COLOR = "#3c40c6"
CORRECT_COLOR = "#44bd32"
INCORRECT_COLOR = "#e84118"
STATS_COLOR = "#f5f6fa"
FONT_NAME = "Segoe UI"

# --- File Constants ---
TEXTS_FILE = "texts.txt"
HIGHSCORE_FILE = "highscore.txt"

class ProTypingTest:
    def __init__(self, root):
        self.root = root
        self.root.title("Professional WPM Typing Test")
        self.root.geometry("900x700")
        self.root.config(padx=40, pady=30, bg=BACKGROUND_COLOR)

        # --- State Variables ---
        self.texts = self.load_texts()
        self.current_text = ""
        self.high_score = self.load_high_score()
        self.start_time = 0
        self.is_running = False
        self.char_index = 0
        self.errors = 0
        self.error_indices = set() # Stores indices of characters that were typed incorrectly
        self.gross_wpm = 0

        self.setup_ui()
        self.reset_test()

    def load_texts(self):
        try:
            with open(TEXTS_FILE, "r", encoding="utf-8") as file:
                return [line.strip() for line in file if line.strip()]
        except FileNotFoundError:
            messagebox.showerror("Error", f"{TEXTS_FILE} not found! Please create it.")
            self.root.destroy()
            return ["The quick brown fox jumps over the lazy dog."]

    def load_high_score(self):
        try:
            with open(HIGHSCORE_FILE, "r") as file:
                return float(file.read())
        except (FileNotFoundError, ValueError):
            return 0.0

    def save_high_score(self, score):
        with open(HIGHSCORE_FILE, "w") as file:
            file.write(f"{score:.2f}")

    def setup_ui(self):
        header_frame = tk.Frame(self.root, bg=BACKGROUND_COLOR)
        header_frame.pack(pady=(0, 20), fill="x")
        
        tk.Label(header_frame, text="Typing Speed Test", font=(FONT_NAME, 36, "bold"), bg=BACKGROUND_COLOR, fg=TEXT_COLOR).pack(side="left")
        self.highscore_label = tk.Label(header_frame, text=f"Best (Net WPM): {self.high_score:.2f}", font=(FONT_NAME, 16), bg=BACKGROUND_COLOR, fg=STATS_COLOR)
        self.highscore_label.pack(side="right", anchor="s")

        stats_frame = tk.Frame(self.root, bg=INPUT_BG_COLOR, padx=20, pady=10)
        stats_frame.pack(fill="x", pady=(0, 20))
        
        self.timer_label = tk.Label(stats_frame, text="Time: 0.0s", font=(FONT_NAME, 14), bg=INPUT_BG_COLOR, fg=STATS_COLOR)
        self.timer_label.pack(side="left", expand=True)
        self.wpm_label = tk.Label(stats_frame, text="WPM: 0", font=(FONT_NAME, 14), bg=INPUT_BG_COLOR, fg=STATS_COLOR)
        self.wpm_label.pack(side="left", expand=True)
        self.accuracy_label = tk.Label(stats_frame, text="Accuracy: 100%", font=(FONT_NAME, 14), bg=INPUT_BG_COLOR, fg=STATS_COLOR)
        self.accuracy_label.pack(side="left", expand=True)
        self.errors_label = tk.Label(stats_frame, text="Errors: 0", font=(FONT_NAME, 14), bg=INPUT_BG_COLOR, fg=STATS_COLOR)
        self.errors_label.pack(side="left", expand=True)

        self.text_display = tk.Text(
            self.root, font=(FONT_NAME, 20), wrap="word", padx=10, pady=10,
            bg=INPUT_BG_COLOR, fg=TEXT_COLOR, bd=0, highlightthickness=0,
            height=6
        )
        self.text_display.pack(fill="x")
        self.text_display.tag_configure("highlight", background=HIGHLIGHT_COLOR)
        self.text_display.tag_configure("correct", foreground=CORRECT_COLOR)
        self.text_display.tag_configure("incorrect", foreground=INCORRECT_COLOR, underline=True)
        self.text_display.bind("<KeyPress>", self.handle_keypress)
        
        self.reset_button = tk.Button(
            self.root, text="Restart Test", font=(FONT_NAME, 16), command=self.reset_test,
            bg="#3498db", fg="white", relief="flat", padx=20, pady=10
        )
        self.reset_button.pack(pady=30)
        
        self.instruction_label = tk.Label(text="Click the text box and start typing to begin!", font=(FONT_NAME, 12, "italic"), bg=BACKGROUND_COLOR, fg="#7f8c8d")
        self.instruction_label.pack()

    def reset_test(self):
        self.is_running = False
        if hasattr(self, 'timer_job'):
            self.root.after_cancel(self.timer_job)

        self.char_index = 0
        self.errors = 0
        self.error_indices.clear()
        self.start_time = 0
        
        self.timer_label.config(text="Time: 0.0s")
        self.wpm_label.config(text="WPM: 0")
        self.accuracy_label.config(text="Accuracy: 100%")
        self.errors_label.config(text="Errors: 0")
        self.instruction_label.config(text="Click the text box and start typing to begin!")

        self.current_text = random.choice(self.texts)
        self.text_display.config(state="normal")
        self.text_display.delete("1.0", tk.END)
        self.text_display.insert("1.0", self.current_text)
        self.text_display.focus_set()
        
        self.highlight_current_char()

    def handle_keypress(self, event):
        # Prevent typing after the test is done
        if self.char_index >= len(self.current_text) and event.keysym != "BackSpace":
            return "break" 
            
        if not self.is_running and event.keysym not in ["Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R", "Caps_Lock", "Tab", "BackSpace"]:
            self.is_running = True
            self.start_time = time.time()
            self.update_stats()
            self.instruction_label.config(text="")

        # --- MAJOR CHANGE: Handle Backspace ---
        if event.keysym == "BackSpace":
            if self.char_index > 0:
                self.char_index -= 1
                # If the character being erased was an error, decrement error count
                if self.char_index in self.error_indices:
                    self.errors -= 1
                    self.error_indices.remove(self.char_index)
                    self.errors_label.config(text=f"Errors: {self.errors}")
                
                # Remove all formatting from the character
                pos = f"1.{self.char_index}"
                self.text_display.tag_remove("correct", pos, f"{pos}+1c")
                self.text_display.tag_remove("incorrect", pos, f"{pos}+1c")
                
                self.highlight_current_char()
            return "break" # Prevent default backspace behavior

        # Ignore other special keys
        if event.keysym in ["Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R", "Caps_Lock", "Tab"]:
            return
            
        expected_char = self.current_text[self.char_index]
        pressed_char = " " if event.keysym == "space" else event.char
        
        start_pos = f"1.{self.char_index}"
        
        if pressed_char == expected_char:
            self.text_display.tag_add("correct", start_pos, f"{start_pos}+1c")
        else:
            self.text_display.tag_add("incorrect", start_pos, f"{start_pos}+1c")
            self.errors += 1
            self.error_indices.add(self.char_index) # Log the index of the error
            self.errors_label.config(text=f"Errors: {self.errors}")
        
        self.char_index += 1
        self.highlight_current_char()

        if self.char_index == len(self.current_text):
            self.finish_test()

        return "break" # Prevents the key press from modifying the Text widget directly

    def highlight_current_char(self):
        self.text_display.tag_remove("highlight", "1.0", tk.END)
        if self.char_index < len(self.current_text):
            pos = f"1.{self.char_index}"
            self.text_display.tag_add("highlight", pos, f"{pos}+1c")

    def update_stats(self):
        if not self.is_running:
            return

        elapsed_time = time.time() - self.start_time
        self.timer_label.config(text=f"Time: {elapsed_time:.1f}s")
        
        if elapsed_time > 0:
            self.gross_wpm = (self.char_index / 5) / (elapsed_time / 60)
            self.wpm_label.config(text=f"WPM: {self.gross_wpm:.2f}")

            if self.char_index > 0:
                accuracy = ((self.char_index - self.errors) / self.char_index) * 100
                self.accuracy_label.config(text=f"Accuracy: {accuracy:.2f}%")

        self.timer_job = self.root.after(100, self.update_stats)

    def finish_test(self):
        self.is_running = False
        self.root.after_cancel(self.timer_job)
        self.text_display.config(state="disabled")

        elapsed_time = time.time() - self.start_time
        total_chars = len(self.current_text)
        final_accuracy = ((total_chars - self.errors) / total_chars) * 100 if total_chars > 0 else 0
        net_wpm = self.gross_wpm * (final_accuracy / 100)

        if net_wpm > self.high_score:
            self.high_score = net_wpm
            self.save_high_score(self.high_score)
            self.highscore_label.config(text=f"Best (Net WPM): {self.high_score:.2f}")
            new_highscore_msg = f"\n\nCongratulations! You've set a new high score!"
        else:
            new_highscore_msg = ""
        
        results_summary = (
            f"--- Test Complete! ---\n\n"
            f"Time Taken: {elapsed_time:.2f} seconds\n"
            f"Gross WPM: {self.gross_wpm:.2f}\n"
            f"Errors: {self.errors}\n"
            f"Accuracy: {final_accuracy:.2f}%\n\n"
            f"Your Final Score (Net WPM): {net_wpm:.2f}"
            f"{new_highscore_msg}"
        )
        messagebox.showinfo("Results", results_summary)

if __name__ == "__main__":
    root = tk.Tk()
    app = ProTypingTest(root)
    root.mainloop()