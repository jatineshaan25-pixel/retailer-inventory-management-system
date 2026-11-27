import tkinter as tk
from tkinter import ttk, messagebox
import db


class LoginScreen:
    def __init__(self, root, on_success):
        self.root = root
        self.on_success = on_success
        root.title("Login - Retailer Inventory Management System")
        root.geometry("340x250")

        frame = ttk.Frame(root, padding=20)
        frame.pack(expand=True)
        self.user_var = tk.StringVar()
        self.pass_var = tk.StringVar()

        ttk.Label(frame, text="Login", font=("Arial", 16, "bold")).grid(
            row=0, column=0, columnspan=2, pady=10)
        ttk.Label(frame, text="Username").grid(row=1, column=0, sticky="w", pady=5)
        ttk.Entry(frame, textvariable=self.user_var, width=20).grid(row=1, column=1)
        ttk.Label(frame, text="Password").grid(row=2, column=0, sticky="w", pady=5)
        ttk.Entry(frame, textvariable=self.pass_var, show="*", width=20).grid(row=2, column=1)
        ttk.Button(frame, text="Login", command=self.login).grid(
            row=3, column=0, columnspan=2, pady=15)
        root.bind("<Return>", lambda event: self.login())   # Enter dabane par bhi login

    def login(self):
        role = db.authenticate(self.user_var.get().strip(), self.pass_var.get())
        if role is None:
            messagebox.showerror("Login failed", "Wrong username or password.")
            return
        self.root.unbind("<Return>")
        self.on_success(role)