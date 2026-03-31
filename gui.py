# gui.py
# Python-based GUI using Tkinter
# NOTE: This file is kept for assignment marks.
# The primary application now uses a web-based GUI (app.py + templates/).
# To run the Tkinter GUI: python gui.py

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
import os

from calculator import MICROSCOPE_MAGNIFICATIONS, UNIT_CONVERSIONS, calculate_real_size
from database import init_db, save_calculation, get_all_calculations, get_calculations_by_user

init_db()

FONT_TITLE  = ("Helvetica", 18, "bold")
FONT_LABEL  = ("Helvetica", 11)
FONT_RESULT = ("Courier", 11)
BG          = "#0f172a"
FG          = "#e2e8f0"
ACCENT      = "#38bdf8"
CARD_BG     = "#1e293b"
BTN_BG      = "#0ea5e9"
BTN_FG      = "#ffffff"
ENTRY_BG    = "#334155"


class MicroscopeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Microscope Size Calculator")
        self.configure(bg=BG)
        self.resizable(True, True)
        self.geometry("820x700")
        self.image_path = None
        self._build_ui()

    # ------------------------------------------------------------------ #
    #  UI Construction                                                     #
    # ------------------------------------------------------------------ #
    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg=ACCENT, pady=12)
        header.pack(fill="x")
        tk.Label(header, text="🔬 Microscope Size Calculator",
                 font=FONT_TITLE, bg=ACCENT, fg=BG).pack()

        # Notebook (tabs)
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook",        background=BG, borderwidth=0)
        style.configure("TNotebook.Tab",    background=CARD_BG, foreground=FG,
                         padding=[14, 6], font=FONT_LABEL)
        style.map("TNotebook.Tab",          background=[("selected", ACCENT)],
                                            foreground=[("selected", BG)])

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=16, pady=16)

        self.calc_tab = tk.Frame(nb, bg=BG)
        self.hist_tab = tk.Frame(nb, bg=BG)
        nb.add(self.calc_tab, text="  Calculate  ")
        nb.add(self.hist_tab, text="  History  ")

        self._build_calc_tab()
        self._build_hist_tab()

    def _build_calc_tab(self):
        frm = tk.Frame(self.calc_tab, bg=CARD_BG, padx=24, pady=20,
                       relief="flat", bd=0)
        frm.pack(padx=20, pady=20, fill="both", expand=True)

        def lbl(text, row, col=0, span=1, anchor="w"):
            tk.Label(frm, text=text, font=FONT_LABEL, bg=CARD_BG,
                     fg=FG).grid(row=row, column=col, columnspan=span,
                                 sticky=anchor, pady=4, padx=4)

        def entry(row, col=1, width=30):
            e = tk.Entry(frm, font=FONT_LABEL, bg=ENTRY_BG, fg=FG,
                         insertbackground=FG, relief="flat", width=width)
            e.grid(row=row, column=col, sticky="ew", pady=4, padx=4)
            return e

        frm.columnconfigure(1, weight=1)

        lbl("Username:", 0)
        self.username_var = entry(0)

        lbl("Specimen Image:", 1)
        img_frame = tk.Frame(frm, bg=CARD_BG)
        img_frame.grid(row=1, column=1, sticky="ew", pady=4, padx=4)
        self.img_label = tk.Label(img_frame, text="No image selected",
                                  font=FONT_LABEL, bg=ENTRY_BG, fg="#94a3b8",
                                  width=28, anchor="w", padx=6)
        self.img_label.pack(side="left", fill="x", expand=True)
        tk.Button(img_frame, text="Browse", command=self._browse_image,
                  bg=BTN_BG, fg=BTN_FG, font=FONT_LABEL, relief="flat",
                  cursor="hand2").pack(side="left", padx=(6, 0))

        self.preview_label = tk.Label(frm, bg=CARD_BG)
        self.preview_label.grid(row=2, column=0, columnspan=2, pady=6)

        lbl("Measured Size (mm):", 3)
        self.size_var = entry(3)

        lbl("Microscope Type:", 4)
        self.micro_var = tk.StringVar()
        micro_cb = ttk.Combobox(frm, textvariable=self.micro_var,
                                values=list(MICROSCOPE_MAGNIFICATIONS.keys()),
                                state="readonly", font=FONT_LABEL, width=38)
        micro_cb.current(0)
        micro_cb.grid(row=4, column=1, sticky="ew", pady=4, padx=4)
        style = ttk.Style()
        style.configure("TCombobox", fieldbackground=ENTRY_BG,
                        background=ENTRY_BG, foreground=FG)

        lbl("Output Unit:", 5)
        self.unit_var = tk.StringVar()
        unit_cb = ttk.Combobox(frm, textvariable=self.unit_var,
                               values=list(UNIT_CONVERSIONS.keys()),
                               state="readonly", font=FONT_LABEL, width=38)
        unit_cb.current(1)  # default µm
        unit_cb.grid(row=5, column=1, sticky="ew", pady=4, padx=4)

        tk.Button(frm, text="  ⟶  Calculate Real Size",
                  command=self._calculate,
                  bg=BTN_BG, fg=BTN_FG, font=("Helvetica", 12, "bold"),
                  relief="flat", cursor="hand2", pady=8
                  ).grid(row=6, column=0, columnspan=2, pady=14, sticky="ew")

        self.result_box = tk.Text(frm, height=7, font=FONT_RESULT,
                                  bg="#0f172a", fg="#4ade80", relief="flat",
                                  state="disabled", wrap="word")
        self.result_box.grid(row=7, column=0, columnspan=2, sticky="ew", pady=4)

    def _build_hist_tab(self):
        top = tk.Frame(self.hist_tab, bg=BG)
        top.pack(fill="x", padx=16, pady=10)

        tk.Label(top, text="Filter by username (blank = all):",
                 font=FONT_LABEL, bg=BG, fg=FG).pack(side="left")
        self.filter_var = tk.Entry(top, font=FONT_LABEL, bg=ENTRY_BG,
                                   fg=FG, insertbackground=FG, width=20,
                                   relief="flat")
        self.filter_var.pack(side="left", padx=8)
        tk.Button(top, text="Load", command=self._load_history,
                  bg=BTN_BG, fg=BTN_FG, font=FONT_LABEL, relief="flat",
                  cursor="hand2").pack(side="left")

        cols = ("ID", "Username", "Microscope", "Measured(mm)",
                "Real Size", "Unit", "Timestamp")
        style = ttk.Style()
        style.configure("Treeview", background=CARD_BG, foreground=FG,
                        fieldbackground=CARD_BG, rowheight=26,
                        font=("Helvetica", 10))
        style.configure("Treeview.Heading", background=ACCENT,
                        foreground=BG, font=("Helvetica", 10, "bold"))

        tree_frame = tk.Frame(self.hist_tab, bg=BG)
        tree_frame.pack(fill="both", expand=True, padx=16, pady=4)

        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings",
                                 yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.tree.yview)

        widths = [40, 120, 220, 100, 100, 80, 140]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self._load_history()

    # ------------------------------------------------------------------ #
    #  Callbacks                                                           #
    # ------------------------------------------------------------------ #
    def _browse_image(self):
        path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff *.gif")])
        if path:
            self.image_path = path
            self.img_label.config(text=os.path.basename(path), fg=FG)
            img = Image.open(path)
            img.thumbnail((300, 200))
            photo = ImageTk.PhotoImage(img)
            self.preview_label.config(image=photo)
            self.preview_label.image = photo

    def _calculate(self):
        username = self.username_var.get().strip()
        size_str  = self.size_var.get().strip()
        micro     = self.micro_var.get()
        unit      = self.unit_var.get()

        if not username:
            messagebox.showerror("Input Error", "Please enter your username."); return
        if not size_str:
            messagebox.showerror("Input Error", "Please enter the measured size."); return

        try:
            size = float(size_str)
        except ValueError:
            messagebox.showerror("Input Error", "Measured size must be a number."); return

        try:
            result = calculate_real_size(size, micro, unit)
        except ValueError as e:
            messagebox.showerror("Calculation Error", str(e)); return

        image_name = os.path.basename(self.image_path) if self.image_path else None
        save_calculation(username, micro, result["magnification"],
                         size, result["real_size"], result["unit_symbol"], image_name)

        output = (
            f"✅ Calculation Successful!\n"
            f"{'─'*45}\n"
            f"User        : {username}\n"
            f"Microscope  : {micro}\n"
            f"Magnification: ×{result['magnification']}\n"
            f"Measured    : {size} mm\n"
            f"Real Size   : {result['real_size']:.6g} {result['unit_symbol']}\n"
            f"{'─'*45}\n"
            f"{result['formula_str']}"
        )
        self.result_box.config(state="normal")
        self.result_box.delete("1.0", "end")
        self.result_box.insert("1.0", output)
        self.result_box.config(state="disabled")
        self._load_history()

    def _load_history(self):
        username = self.filter_var.get().strip() if hasattr(self, "filter_var") else ""
        rows = get_calculations_by_user(username) if username else get_all_calculations()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for r in rows:
            self.tree.insert("", "end", values=(
                r["id"], r["username"], r["microscope_type"],
                r["measured_size"], f"{r['real_size']:.6g}", r["unit"], r["timestamp"]
            ))


if __name__ == "__main__":
    app = MicroscopeApp()
    app.mainloop()
