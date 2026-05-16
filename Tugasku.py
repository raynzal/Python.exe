import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
import sys
import os
from datetime import datetime, timedelta


# --- Agar bisa dikompilasi jadi .exe dengan benar (PyInstaller) ---
def resource_path(relative_path):
    """Mendapatkan path file yang benar ketika dijalankan dari file .exe"""
    try:
        # Saat dijalankan dari file .exe (bundle)
        base_path = sys._MEIPASS
    except Exception:
        # Saat dijalankan dari skrip Python biasa
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)
# ------------------------------------------------------------------


# === DATABASE SETUP ===
def init_db():
    conn = sqlite3.connect("todo.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            completed INTEGER NOT NULL DEFAULT 0,
            deadline TEXT
        )
    """)
    conn.commit()
    conn.close()


# === APP UTAMA ===
class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🌙 To-Do List Pro | Deadline Tracker")
        self.root.geometry("560x640")
        self.root.config(bg="#14141f")
        self.root.resizable(False, False)

        self.filter = "all"

        # HEADER
        header = tk.Label(
            root,
            text="✨ To-Do List Premium ✨",
            font=("Poppins", 20, "bold"),
            fg="#00ffc3",
            bg="#14141f"
        )
        header.pack(pady=(15, 2))

        subtitle = tk.Label(
            root,
            text="Kelola waktu dan tugasmu dengan gaya!",
            font=("Poppins", 10),
            fg="#9a9a9a",
            bg="#14141f"
        )
        subtitle.pack(pady=(0, 8))

        # LABEL TANGGAL SEKARANG
        today = datetime.now().strftime("%A, %d %B %Y")
        self.date_label = tk.Label(
            root,
            text=f"📅 {today}",
            font=("Poppins", 11, "bold"),
            fg="#00ffc3",
            bg="#14141f"
        )
        self.date_label.pack(pady=(0, 10))

        # FRAME INPUT
        input_frame = tk.Frame(root, bg="#14141f")
        input_frame.pack(pady=10)

        self.entry = tk.Entry(
            input_frame,
            width=25,
            font=("Poppins", 12),
            relief="flat",
            bg="#1f1f2e",
            fg="white",
            insertbackground="white",
            highlightthickness=1,
            highlightcolor="#00ffc3"
        )
        self.entry.pack(side=tk.LEFT, padx=(0, 8))
        self.entry.bind("<Return>", lambda e: self.add_task())

        self.deadline_entry = tk.Entry(
            input_frame,
            width=10,
            font=("Poppins", 12),
            relief="flat",
            bg="#1f1f2e",
            fg="#cccccc",
            insertbackground="white",
            highlightthickness=1,
            highlightcolor="#00ffc3"
        )
        self.deadline_entry.insert(0, "YYYY-MM-DD")
        self.deadline_entry.pack(side=tk.LEFT, padx=(0, 8))

        add_btn = tk.Button(
            input_frame,
            text="➕ Tambah",
            command=self.add_task,
            bg="#00ffc3",
            fg="#14141f",
            font=("Poppins", 10, "bold"),
            relief="flat",
            padx=10,
            cursor="hand2"
        )
        add_btn.pack(side=tk.LEFT)
        self._add_hover(add_btn, "#00ffc3", "#0be6ac")

        # FILTER TOMBOL
        filter_frame = tk.Frame(root, bg="#14141f")
        filter_frame.pack(pady=10)

        for text, mode in [("🌐 Semua", "all"), ("🕓 Aktif", "active"), ("✅ Selesai", "completed")]:
            btn = tk.Button(
                filter_frame,
                text=text,
                command=lambda m=mode: self.set_filter(m),
                bg="#1f1f2e",
                fg="white",
                relief="flat",
                font=("Poppins", 9),
                padx=8,
                pady=2,
                cursor="hand2"
            )
            btn.pack(side=tk.LEFT, padx=5)
            setattr(self, f"btn_{mode}", btn)
            self._add_hover(btn, "#1f1f2e", "#292942")

        self.update_filter_buttons()

        # SCROLL AREA
        self.tasks_frame = tk.Frame(root, bg="#14141f")
        self.tasks_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.canvas = tk.Canvas(self.tasks_frame, bg="#14141f", highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.tasks_frame, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="#14141f")

        self.scrollable_frame.bind(
            "<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )
        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        # MUAT DATA
        self.load_tasks()
        self.check_deadlines()

    # --- Efek Hover ---
    def _add_hover(self, widget, normal, hover):
        def on_enter(e): widget.config(bg=hover)
        def on_leave(e): widget.config(bg=normal)
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)

    # --- FILTER ---
    def set_filter(self, mode):
        self.filter = mode
        self.update_filter_buttons()
        self.load_tasks()

    def update_filter_buttons(self):
        for mode in ["all", "active", "completed"]:
            btn = getattr(self, f"btn_{mode}")
            btn.config(bg="#1f1f2e", fg="white", font=("Poppins", 9))
            if mode == self.filter:
                btn.config(bg="#00ffc3", fg="#14141f", font=("Poppins", 9, "bold"))

    # --- TAMBAH TUGAS ---
    def add_task(self):
        title = self.entry.get().strip()
        deadline = self.deadline_entry.get().strip()
        if not title:
            messagebox.showwarning("Peringatan", "Judul tugas tidak boleh kosong!")
            return
        if deadline == "YYYY-MM-DD" or deadline == "":
            deadline = None
        else:
            try:
                datetime.strptime(deadline, "%Y-%m-%d")
            except ValueError:
                messagebox.showwarning("Format Salah", "Gunakan format tanggal YYYY-MM-DD!")
                return

        conn = sqlite3.connect("todo.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO tasks (title, completed, deadline) VALUES (?, ?, ?)", (title, 0, deadline))
        conn.commit()
        conn.close()

        self.entry.delete(0, tk.END)
        self.deadline_entry.delete(0, tk.END)
        self.deadline_entry.insert(0, "YYYY-MM-DD")
        self.load_tasks()

    # --- TOGGLE, HAPUS ---
    def toggle_task(self, task_id, var):
        completed = 1 if var.get() else 0
        conn = sqlite3.connect("todo.db")
        cursor = conn.cursor()
        cursor.execute("UPDATE tasks SET completed = ? WHERE id = ?", (completed, task_id))
        conn.commit()
        conn.close()
        self.load_tasks()

    def delete_task(self, task_id):
        conn = sqlite3.connect("todo.db")
        cursor = conn.cursor()
        cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
        conn.commit()
        conn.close()
        self.load_tasks()

    # --- MUAT ULANG ---
    def load_tasks(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        conn = sqlite3.connect("todo.db")
        cursor = conn.cursor()
        if self.filter == "active":
            cursor.execute("SELECT id, title, completed, deadline FROM tasks WHERE completed = 0")
        elif self.filter == "completed":
            cursor.execute("SELECT id, title, completed, deadline FROM tasks WHERE completed = 1")
        else:
            cursor.execute("SELECT id, title, completed, deadline FROM tasks")
        tasks = cursor.fetchall()
        conn.close()

        if not tasks:
            tk.Label(
                self.scrollable_frame,
                text="🌌 Tidak ada tugas saat ini",
                fg="#777",
                bg="#14141f",
                font=("Poppins", 12, "italic")
            ).pack(pady=20)
        else:
            for task_id, title, completed, deadline in tasks:
                task_frame = tk.Frame(self.scrollable_frame, bg="#1f1f2e", pady=6, padx=10)
                task_frame.pack(fill=tk.X, pady=4)
                self._add_hover(task_frame, "#1f1f2e", "#292942")

                var = tk.BooleanVar(value=bool(completed))
                fg = "#aaaaaa" if completed else "white"

                check = tk.Checkbutton(
                    task_frame,
                    text=title,
                    variable=var,
                    command=lambda tid=task_id, v=var: self.toggle_task(tid, v),
                    font=("Poppins", 11),
                    fg=fg,
                    bg=task_frame["bg"],
                    selectcolor=task_frame["bg"],
                    activebackground=task_frame["bg"],
                    anchor="w"
                )
                check.pack(side=tk.LEFT, fill=tk.X, expand=True)

                # Label deadline
                if deadline:
                    try:
                        date_obj = datetime.strptime(deadline, "%Y-%m-%d").date()
                        today = datetime.now().date()
                        if date_obj > today:
                            color = "#00ff88"
                        elif date_obj == today:
                            color = "#ffd54d"
                        else:
                            color = "#ff4d4d"
                        lbl = tk.Label(
                            task_frame,
                            text=f"⏰ {deadline}",
                            font=("Poppins", 9, "bold"),
                            fg=color,
                            bg=task_frame["bg"]
                        )
                        lbl.pack(side=tk.RIGHT)
                    except:
                        pass

                # Tombol hapus
                del_btn = tk.Button(
                    task_frame,
                    text="✖",
                    command=lambda tid=task_id: self.delete_task(tid),
                    bg="#ff4d4d",
                    fg="white",
                    font=("Poppins", 9, "bold"),
                    relief="flat",
                    width=3,
                    cursor="hand2"
                )
                del_btn.pack(side=tk.RIGHT, padx=(5, 0))
                self._add_hover(del_btn, "#ff4d4d", "#ff6666")

    # --- NOTIFIKASI DEADLINE ---
    def check_deadlines(self):
        conn = sqlite3.connect("todo.db")
        cursor = conn.cursor()
        cursor.execute("SELECT title, deadline FROM tasks WHERE completed = 0 AND deadline IS NOT NULL")
        tasks = cursor.fetchall()
        conn.close()

        now = datetime.now().date()
        for title, deadline_str in tasks:
            try:
                date = datetime.strptime(deadline_str, "%Y-%m-%d").date()
                if date == now:
                    messagebox.showinfo("⏰ Deadline Hari Ini", f"Tugas '{title}' harus diselesaikan hari ini!")
                elif date < now:
                    messagebox.showwarning("⚠️ Deadline Terlewat", f"Tugas '{title}' sudah lewat tenggat!")
                elif date - timedelta(days=1) == now:
                    messagebox.showinfo("🔔 Pengingat", f"Tugas '{title}' ndang kerjake sesok di kumpulke ({deadline_str})!")
            except:
                pass

        self.root.after(60000, self.check_deadlines)  # cek tiap 60 detik


# === JALANKAN APLIKASI ===
if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
