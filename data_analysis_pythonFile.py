import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import filedialog, Scrollbar, Canvas, Frame, Label
import os
import re

def extract_metadata(filename):
    base = os.path.basename(filename)
    pattern = r"(sess\d+)[-_](trial\d+)[-_]?([A-Za-z0-9]+)?[-_]?([A-Za-z0-9]+)?"
    match = re.search(pattern, base)
    if match:
        sess = match.group(1)
        trial = match.group(2) 
        Game = match.group(3) if match.group(3) else "UnknownGame"
        mech = match.group(4) if match.group(4) else "UnknownMech"
        return f"Session: {sess} | Trial: {trial} | Mechanism: {mech} | Game: {Game}"
    else:
        return "Metadata: Unknown Format"

def read_csv_skipping_metadata(file_path):
    with open(file_path, 'r') as f:
        lines = f.readlines()

    data_start_line = None
    for i, line in enumerate(lines):
        stripped = line.strip()
        if not stripped.startswith(":") and ',' in stripped:
            data_start_line = i
            break

    if data_start_line is None:
        raise ValueError("No CSV header found in the file.")

    return pd.read_csv(file_path, skiprows=data_start_line)

def clear_content_frame():
    for widget in content_frame.winfo_children():
        widget.destroy()

def add_chart(fig):
    global row, col_index
    chart = FigureCanvasTkAgg(fig, content_frame)
    widget = chart.get_tk_widget()
    widget.grid(row=row, column=col_index, padx=10, pady=10)
    col_index += 1
    if col_index >= columns_per_row:
        col_index = 0
        row += 1

def load_and_plot_csv(file_path):
    global row, col_index
    df = read_csv_skipping_metadata(file_path)
    device_time = df.iloc[:, 0]

    skip_cols = ['PacketNumber','ErrorDiff','ErrorSum','Error','ErrorStatus','Desired','Torque', 'Status', 'DataType', 'Calibration', 'Button', 'ControlType', 'DeviceRunTime','AanInitialPosition','AanTargetPosition', 'Mechanism']
    text_cols = df.select_dtypes(include='object').columns.difference(skip_cols)
    numeric_cols = df.select_dtypes(include='number').columns.difference(skip_cols)

    df_encoded = df.copy()
    for col in text_cols:
        df_encoded[col] = df[col].astype('category').cat.codes

    clear_content_frame()

    metadata = extract_metadata(file_path)
    metadata_label.config(text=metadata)

    row = 0
    col_index = 0

    for col in numeric_cols:
        fig, ax = plt.subplots(figsize=(4, 3))
        ax.plot(device_time, df[col], label=col, color='steelblue')
        ax.set_title(f"{col} vs DeviceTime")
        ax.set_xlabel("DeviceTime")
        ax.set_ylabel(col)
        ax.set_xticks(device_time[::len(device_time)//5 if len(device_time) > 5 else 1])  # spread ticks
        ax.tick_params(axis='x', rotation=45)
        ax.grid(True)
        fig.tight_layout()
        add_chart(fig)

    for col in text_cols:
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.step(device_time, df_encoded[col], where='post', label=col, color='orange', marker='o')
        ax.set_title(f"{col} (categorical) vs DeviceTime")
        ax.set_xlabel("DeviceTime")
        ax.set_ylabel(col)
        ax.set_yticks(range(len(df[col].astype('category').cat.categories)))
        ax.set_yticklabels(df[col].astype('category').cat.categories)
        ax.set_xticks(device_time[::len(device_time)//5 if len(device_time) > 5 else 1])
        ax.tick_params(axis='x', rotation=45)
        ax.grid(True)
        fig.tight_layout()
        add_chart(fig)

    content_frame.update_idletasks()
    canvas.configure(scrollregion=canvas.bbox("all"))

def load_and_plot_rom_csv():
    global row, col_index
    file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
    if not file_path:
        return

    df = pd.read_csv(file_path, parse_dates=["DateTime"])
    clear_content_frame()
    metadata_label.config(text="ROM Data")

    row = 0
    col_index = 0

    def plot_min_max(ymin, ymax, label):
        fig, ax = plt.subplots(figsize=(5, 3))
        ax.plot(df["DateTime"], df[ymin], label=ymin, marker='o')
        ax.plot(df["DateTime"], df[ymax], label=ymax, marker='x')
        ax.set_title(f"{label} Min/Max")
        ax.set_xlabel("DateTime")
        ax.set_ylabel("Degrees")

        # Set only unique datetime values on x-axis
        unique_dates = df["DateTime"].dt.strftime("%d-%m-%Y %H:%M:%S").unique()
        ax.set_xticks(df["DateTime"].unique())
        ax.set_xticklabels(unique_dates, rotation=45, ha='right')

        ax.grid(True)
        ax.legend()
        fig.tight_layout()
        add_chart(fig)


    plot_min_max("AromMin", "AromMax", "AROM")
    plot_min_max("PromMin", "PromMax", "PROM")
    plot_min_max("APromMin", "APromMax", "APROM")

    content_frame.update_idletasks()
    canvas.configure(scrollregion=canvas.bbox("all"))

def select_file():
    file_path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
    if file_path:
        load_and_plot_csv(file_path)

# ---------------- GUI Setup -----------------
root = tk.Tk()
root.title("Scrollable Graph Viewer")

metadata_label = Label(root, text="Select a file to view session info...", font=("Arial", 12, "bold"), pady=5)
metadata_label.pack()

btn_frame = Frame(root)
btn_frame.pack(fill=tk.X, padx=10, pady=5)
load_btn = tk.Button(btn_frame, text="Select RawData File", command=select_file)
load_btn.pack(side=tk.LEFT, padx=5)

rom_btn = tk.Button(btn_frame, text="Select ROM File", command=load_and_plot_rom_csv)
rom_btn.pack(side=tk.LEFT, padx=5)

outer_frame = Frame(root)
outer_frame.pack(fill=tk.BOTH, expand=True)

canvas = Canvas(outer_frame, bg='white')
canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

v_scrollbar = Scrollbar(outer_frame, orient=tk.VERTICAL, command=canvas.yview)
h_scrollbar = Scrollbar(root, orient=tk.HORIZONTAL, command=canvas.xview)
canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)

content_frame = Frame(canvas)
canvas.create_window((0, 0), window=content_frame, anchor="nw")

def on_frame_configure(event):
    canvas.configure(scrollregion=canvas.bbox("all"))
content_frame.bind("<Configure>", on_frame_configure)

def _on_mousewheel(event):
    canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
canvas.bind_all("<MouseWheel>", _on_mousewheel)

def _on_shift_mousewheel(event):
    canvas.xview_scroll(int(-1 * (event.delta / 120)), "units")
canvas.bind_all("<Shift-MouseWheel>", _on_shift_mousewheel)

columns_per_row = 3
row = 0
col_index = 0

root.mainloop()
