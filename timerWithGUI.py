import tkinter as tk
from logging import info
from tkinter import messagebox

import pyglet

pyglet.font.add_file("Minecraft.ttf")

PROGRAM_NAME = "Simple Interval Timer"
LENGTH_WIDTH = "350x400"


class IntervalTimerApp:
    def __init__(self, root):
        self.root = root
        self.root.title(PROGRAM_NAME)
        self.root.geometry(LENGTH_WIDTH)
        self.root.resizable(False, False)

        # --- Variables to track the timer's state ---
        self.is_running = False
        self.current_seconds = 0
        self.main_duration = 0
        self.interval_duration = 0
        self.current_phase = "Main"
        self.cycle_count = 1

        # --- UI Setup ---
        self.setup_ui()

    def setup_ui(self):
        """Creates all the labels, text boxes, and buttons for the window."""

        # Menubar
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        # File Menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Info", command=self.show_info)

        # Instructions
        tk.Label(
            self.root, text="Enter time (e.g., '5 m' or '30 s'):", font=("Arial", 10)
        ).pack(pady=10)

        # Main Timer Input
        tk.Label(self.root, text="Main Timer:").pack()
        self.main_entry = tk.Entry(self.root, justify="center")
        self.main_entry.pack()

        # Interval Timer Input
        tk.Label(self.root, text="Interval Timer:").pack()
        self.interval_entry = tk.Entry(self.root, justify="center")
        self.interval_entry.pack()

        # Start, Stop & Reset Buttons
        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=15)

        self.start_btn = tk.Button(
            button_frame,
            text="Start",
            command=self.start_timer,
            width=10,
            bg="lightgreen",
        )
        self.start_btn.grid(row=0, column=0, padx=5)

        self.stop_btn = tk.Button(
            button_frame, text="Stop", command=self.stop_timer, width=10, bg="salmon"
        )
        self.stop_btn.grid(row=0, column=1, padx=5)

        self.reset_btn = tk.Button(
            button_frame,
            text="Reset",
            command=self.reset_timer,
            width=10,
            bg="lightblue",
        )
        self.reset_btn.grid(row=0, column=2, padx=5)
        self.stop_btn.config(state="disabled")  # Disabled until timer starts

        # Display Labels (Cycle, Phase, Clock)
        self.cycle_label = tk.Label(
            self.root, text="Cycle: 1", font=("Arial", 12, "bold")
        )
        self.cycle_label.pack(pady=10)

        self.phase_label = tk.Label(
            self.root, text="Ready to start!", font=("Arial", 14)
        )
        self.phase_label.pack()

        self.clock_label = tk.Label(self.root, text="00:00", font=("Minecraft", 48))
        self.clock_label.pack(pady=10)

        # key bindings
        self.root.bind("<Return>", self.start_timer)
        self.root.bind("<Escape>", self.stop_timer)

    def show_info(self):
        info_window = tk.Toplevel(self.root)
        info_window.title("Info")
        info_window.geometry("250x100")
        info_window.resizable(False, False)
        tk.Label(
            info_window,
            text="Simple interval Timer\nVersion 0.1BETA",
            font=("Arial", 9),
        ).pack(pady=20)

    def parse_time(self, user_input: str) -> int:
        """Converts the string input (e.g. '5 m') into total seconds."""
        try:
            parts = user_input.strip().lower().split()
            if len(parts) != 2:
                return -1  # Indicates an error

            value = float(parts[0])
            unit = parts[1]

            if value <= 0:
                return -1  # Invalid value
            elif unit in ["m", "min", "minutes"]:
                return int(value * 60)
            elif unit in ["s", "sec", "seconds"]:
                return int(value)
            else:
                return -1
        except ValueError:
            return -1

    def start_timer(self, event=None):
        """Triggered when the Start button is clicked."""
        if self.is_running:
            return  # Prevent starting multiple timers at once

        # Parse inputs
        main_sec = self.parse_time(self.main_entry.get())
        int_sec_raw = self.interval_entry.get()

        if main_sec == 0 or main_sec == -1:  # Main timer cannot be 0 or invalid
            messagebox.showerror(
                title="Invalid Input",
                message="Main Timer: cannot be 0 or Invalid format",
            )
            return

        if int_sec_raw.strip() == "":
            int_sec = 0
        else:
            int_sec = self.parse_time(int_sec_raw)

            if int_sec == -1:  # Interval timer cannot be invalid
                messagebox.showerror(
                    title="Invalid Input",
                    message="Please use a number followed by 'm' or 's'.\nExample: '5 m'",
                )
                return

        # Save durations and reset state
        self.main_duration = main_sec
        self.interval_duration = int_sec
        self.current_seconds = self.main_duration
        self.current_phase = "Main"
        self.cycle_count = 1
        self.is_running = True

        # Update UI buttons and labels
        self.start_btn.config(state="disabled")
        self.stop_btn.config(state="normal")
        self.cycle_label.config(text=f"Cycle: {self.cycle_count}")
        self.phase_label.config(text="Main Timer", fg="blue")

        # Start the countdown loop
        self.update_clock()

    def stop_timer(self, event=None):
        """Triggered when the Stop button is clicked."""
        self.is_running = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")
        self.phase_label.config(text="Timer Stopped", fg="red")

    def reset_timer(self):
        """Resets Timer to 00:00 and resets cycle count."""
        self.current_seconds = 0
        self.cycle_count = 0
        self.clock_label.config(text="00:00")
        self.cycle_label.config(text=f"Cycle: {self.cycle_count}")
        self.phase_label.config(text="Main Timer", fg="blue")
        self.is_running = False
        self.start_btn.config(state="normal")
        self.stop_btn.config(state="disabled")

    def update_clock(self):
        """The main loop that updates the display every second."""
        if not self.is_running:
            return  # Stop updating if the timer was stopped

        # Calculate minutes and seconds
        mins, secs = divmod(self.current_seconds, 60)
        self.clock_label.config(text=f"{mins:02d}:{secs:02d}")

        if self.current_seconds > 0:
            self.current_seconds -= 1
            # Schedule this exact function to run again in 1000ms (1 second)
            self.root.after(1000, self.update_clock)
        else:
            # Time hit 0, switch phases!
            self.switch_phase()

    def switch_phase(self):
        """Handles switching between Main and Interval, and updates cycles."""
        if self.current_phase == "Main":
            self.current_phase = "Interval"
            self.current_seconds = self.interval_duration
            self.phase_label.config(text="Interval Timer", fg="orange")
        else:
            self.current_phase = "Main"
            self.current_seconds = self.main_duration
            self.cycle_count += 1
            self.cycle_label.config(text=f"Cycle: {self.cycle_count}")
            self.phase_label.config(text="Main Timer", fg="blue")

        # Continue the countdown with the new phase
        self.update_clock()


if __name__ == "__main__":
    # Create the main window and start the application
    root = tk.Tk()
    app = IntervalTimerApp(root)
    root.mainloop()  # This keeps the window open and listening for clicks
