import tkinter as tk
from tkinter import messagebox
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import db


def show_sales_chart(parent):
    sales = db.get_sales_summary()
    if not sales:
        messagebox.showinfo("No data", "No sales recorded yet.")
        return

    win = tk.Toplevel(parent)
    win.title("Sales Report")
    fig = Figure(figsize=(10, 4), dpi=100)

    # Chart 1: kis product ki kitni quantity bikhi
    ax1 = fig.add_subplot(121)
    ax1.bar([row[0] for row in sales], [row[1] for row in sales], color="#E8772B")
    ax1.set_title("Units sold per product")
    ax1.set_ylabel("Units sold")

    # Chart 2: abhi ka stock aur threshold
    products = db.get_products()
    names = [p[1] for p in products]
    ax2 = fig.add_subplot(122)
    ax2.bar(names, [p[3] for p in products], color="#3B3F4A", label="Current stock")
    ax2.plot(names, [p[4] for p in products], color="red", marker="o", label="Threshold")
    ax2.set_title("Current stock vs threshold")
    ax2.legend()

    fig.tight_layout()
    canvas = FigureCanvasTkAgg(fig, master=win)
    canvas.draw()
    canvas.get_tk_widget().pack(fill="both", expand=True)