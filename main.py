import tkinter as tk
import db
from gui import InventoryApp
from login import LoginScreen


def main():
    db.init_db()
    root = tk.Tk()

    def start_app(role):
        for widget in root.winfo_children():   # login screen hata do
            widget.destroy()
        InventoryApp(root, role)

    LoginScreen(root, start_app)
    root.mainloop()


if __name__ == "__main__":
    main()