import threading
import queue
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from lupa import LuaRuntime

APP_NAME = "PARSA Lua Executor"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")


class LuaApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1100x720")
        self.minsize(850, 560)
        self.configure(fg_color="#101018")
        self.events = queue.Queue()
        self.current_file = None
        self.build_ui()
        self.after(80, self.poll_events)

    def build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="#191927", corner_radius=14)
        header.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 10))
        header.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(header, text="PARSA", text_color="#b58cff",
                     font=ctk.CTkFont(size=25, weight="bold")).grid(
                         row=0, column=0, padx=(18, 8), pady=14)
        ctk.CTkLabel(header, text="LUA EXECUTOR  •  LOCAL LUA SANDBOX",
                     text_color="#d8d5e5",
                     font=ctk.CTkFont(size=13, weight="bold")).grid(
                         row=0, column=1, sticky="w", padx=8)
        ctk.CTkLabel(header, text="v1.0", text_color="#8e8aa3").grid(
            row=0, column=2, padx=18)

        editor_card = ctk.CTkFrame(self, fg_color="#191927", corner_radius=14)
        editor_card.grid(row=1, column=0, sticky="nsew", padx=16, pady=6)
        editor_card.grid_rowconfigure(1, weight=1)
        editor_card.grid_columnconfigure(0, weight=1)

        toolbar = ctk.CTkFrame(editor_card, fg_color="transparent")
        toolbar.grid(row=0, column=0, sticky="ew", padx=12, pady=10)
        ctk.CTkLabel(toolbar, text="CODE EDITOR", text_color="#b58cff",
                     font=ctk.CTkFont(size=12, weight="bold")).pack(side="left", padx=(4, 12))
        ctk.CTkButton(toolbar, text="New", width=72, command=self.new_file).pack(side="left", padx=4)
        ctk.CTkButton(toolbar, text="Open", width=72, command=self.open_file).pack(side="left", padx=4)
        ctk.CTkButton(toolbar, text="Save", width=72, command=self.save_file).pack(side="left", padx=4)
        ctk.CTkButton(toolbar, text="▶  Run Lua", width=112, fg_color="#7046c8",
                      hover_color="#865ce0", command=self.run_code).pack(side="right", padx=4)

        self.editor = ctk.CTkTextbox(editor_card, corner_radius=10, fg_color="#0d0d15",
                                     text_color="#e8e4f5", font=("Consolas", 14),
                                     wrap="none", undo=True)
        self.editor.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.editor.insert("1.0", '-- Welcome to PARSA Lua Executor!\nprint("Hello from Lua!")\n\nlocal score = 10\nprint("Score:", score)\n')

        console = ctk.CTkFrame(self, fg_color="#191927", corner_radius=14)
        console.grid(row=2, column=0, sticky="ew", padx=16, pady=(6, 16))
        console.grid_columnconfigure(0, weight=1)
        console_head = ctk.CTkFrame(console, fg_color="transparent")
        console_head.grid(row=0, column=0, sticky="ew", padx=12, pady=(8, 2))
        ctk.CTkLabel(console_head, text="OUTPUT / CONSOLE", text_color="#b58cff",
                     font=ctk.CTkFont(size=12, weight="bold")).pack(side="left")
        ctk.CTkButton(console_head, text="Clear", width=65, height=26,
                      command=self.clear_output).pack(side="right")
        self.output = ctk.CTkTextbox(console, height=145, corner_radius=10,
                                      fg_color="#0d0d15", text_color="#b9f6ca",
                                      font=("Consolas", 12), wrap="word")
        self.output.grid(row=1, column=0, sticky="ew", padx=12, pady=(4, 12))
        self.output.configure(state="disabled")
        self.write_output("Ready. This app runs standard Lua locally; it does not connect to Roblox.")

    def write_output(self, message):
        self.output.configure(state="normal")
        self.output.insert("end", str(message) + ("" if str(message).endswith("\n") else "\n"))
        self.output.see("end")
        self.output.configure(state="disabled")

    def clear_output(self):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")

    def new_file(self):
        self.editor.delete("1.0", "end")
        self.current_file = None
        self.title(APP_NAME)

    def open_file(self):
        name = filedialog.askopenfilename(filetypes=[("Lua files", "*.lua"), ("Text files", "*.txt")])
        if not name:
            return
        try:
            self.editor.delete("1.0", "end")
            self.editor.insert("1.0", Path(name).read_text(encoding="utf-8"))
            self.current_file = Path(name)
            self.title(f"{APP_NAME} — {self.current_file.name}")
        except Exception as exc:
            messagebox.showerror("Open failed", str(exc))

    def save_file(self):
        path = self.current_file
        if path is None:
            name = filedialog.asksaveasfilename(defaultextension=".lua",
                                                filetypes=[("Lua files", "*.lua")])
            if not name:
                return
            path = Path(name)
        try:
            path.write_text(self.editor.get("1.0", "end-1c"), encoding="utf-8")
            self.current_file = path
            self.title(f"{APP_NAME} — {path.name}")
            self.write_output(f"Saved: {path}")
        except Exception as exc:
            messagebox.showerror("Save failed", str(exc))

    def run_code(self):
        source = self.editor.get("1.0", "end-1c")
        self.write_output("> Running...")
        threading.Thread(target=self.execute_lua, args=(source,), daemon=True).start()

    def execute_lua(self, source):
        try:
            lua = LuaRuntime(unpack_returned_tuples=True)
            lua.globals()["print"] = lambda *args: self.events.put(
                ("output", "\\t".join(str(x) for x in args)))
            lua.execute(source)
            self.events.put(("output", "✓ Execution finished."))
        except Exception as exc:
            self.events.put(("error", f"Lua error: {exc}"))

    def poll_events(self):
        try:
            while True:
                _, message = self.events.get_nowait()
                self.write_output(message)
        except queue.Empty:
            pass
        self.after(80, self.poll_events)


if __name__ == "__main__":
    LuaApp().mainloop()
