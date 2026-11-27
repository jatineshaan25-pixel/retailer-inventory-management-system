import tkinter as tk
from tkinter import ttk, messagebox
import db
import reports


class InventoryApp:
    def __init__(self, root, role="staff"):
        self.root = root
        self.role = role
        self.root.title(f"Retailer Inventory Management System - {role.title()}")
        self.root.geometry("920x540")
        self.selected_id = None          # kaunsa product table mein select hai

        # StringVar = Entry box ki value rakhne wala dabba
        self.name_var = tk.StringVar()
        self.price_var = tk.StringVar()
        self.stock_var = tk.StringVar()
        self.threshold_var = tk.StringVar()
        self.qty_var = tk.StringVar()

        self.build_form()
        self.build_table()
        self.build_actions()
        self.refresh_table()
        self.apply_role()

    # ---------- SCREEN BANANE WALE FUNCTIONS ----------
    def build_form(self):
        frame = ttk.LabelFrame(self.root, text="Product Details", padding=10)
        frame.grid(row=0, column=0, padx=10, pady=10, sticky="n")

        fields = [("Name", self.name_var), ("Price", self.price_var),
                  ("Opening Stock", self.stock_var), ("Low-stock Threshold", self.threshold_var)]
        for i, (label, var) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky="w", pady=4)
            ttk.Entry(frame, textvariable=var, width=18).grid(row=i, column=1, pady=4, padx=5)

        self.admin_buttons = [
            ttk.Button(frame, text="Add", command=self.add_product),
            ttk.Button(frame, text="Update", command=self.update_product),
            ttk.Button(frame, text="Delete", command=self.delete_product),
        ]
        self.admin_buttons[0].grid(row=4, column=0, pady=10)
        self.admin_buttons[1].grid(row=4, column=1, pady=10)
        self.admin_buttons[2].grid(row=5, column=0, pady=3)
        ttk.Button(frame, text="Clear", command=self.clear_form).grid(row=5, column=1, pady=3)

    def build_table(self):
        frame = ttk.LabelFrame(self.root, text="Inventory", padding=10)
        frame.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        self.root.columnconfigure(1, weight=1)
        self.root.rowconfigure(0, weight=1)

        columns = ("id", "name", "price", "stock", "threshold")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=14)
        for col, text, width in [("id", "ID", 50), ("name", "Product", 200),
                                 ("price", "Price", 80), ("stock", "Stock", 80),
                                 ("threshold", "Threshold", 90)]:
            self.tree.heading(col, text=text)
            self.tree.column(col, width=width, anchor="center")
        self.tree.tag_configure("low", background="#FDE0D0", foreground="#B03A00")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

    def build_actions(self):
        frame = ttk.LabelFrame(self.root, text="Sell / Restock (select a product first)", padding=10)
        frame.grid(row=1, column=0, columnspan=2, padx=10, pady=5, sticky="ew")
        ttk.Label(frame, text="Quantity").grid(row=0, column=0)
        ttk.Entry(frame, textvariable=self.qty_var, width=10).grid(row=0, column=1, padx=8)
        ttk.Button(frame, text="Sell Item", command=self.sell_item).grid(row=0, column=2, padx=8)
        ttk.Button(frame, text="Restock Item", command=self.restock_item).grid(row=0, column=3, padx=8)
        self.status = ttk.Label(frame, text="Ready", foreground="gray")
        self.status.grid(row=0, column=4, padx=20)
        self.reports_btn = ttk.Button(frame, text="Sales Report", command=self.show_report)
        self.reports_btn.grid(row=0, column=5, padx=8)

    # ---------- HELPER FUNCTIONS ----------
    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for pid, name, price, stock, threshold in db.get_products():
            tag = ("low",) if stock < threshold else ()
            self.tree.insert("", "end", iid=str(pid),
                             values=(pid, name, price, stock, threshold), tags=tag)
        if self.selected_id is not None and self.tree.exists(str(self.selected_id)):
            self.tree.selection_set(str(self.selected_id))

    def apply_role(self):
        if self.role != "admin":        # staff ko ye buttons nahi milenge
            for button in self.admin_buttons:
                button.config(state="disabled")
            self.reports_btn.config(state="disabled")

    def show_report(self):
        reports.show_sales_chart(self.root)

    def clear_form(self):
        self.selected_id = None
        for var in (self.name_var, self.price_var, self.stock_var, self.threshold_var, self.qty_var):
            var.set("")
        self.tree.selection_remove(self.tree.selection())

    def on_select(self, event):
        selection = self.tree.selection()
        if not selection:
            return
        values = self.tree.item(selection[0], "values")
        self.selected_id = int(values[0])
        self.name_var.set(values[1])
        self.price_var.set(values[2])
        self.stock_var.set(values[3])
        self.threshold_var.set(values[4])

    def read_form(self, need_stock):
        """Form se values padho aur check karo. Galat ho to ValueError."""
        name = self.name_var.get().strip()
        if not name:
            raise ValueError("Product name is required.")
        try:
            price = float(self.price_var.get())
            threshold = int(self.threshold_var.get())
            stock = int(self.stock_var.get()) if need_stock else None
        except ValueError:
            raise ValueError("Price, stock and threshold must be valid numbers.")
        if price < 0 or threshold < 0 or (need_stock and stock < 0):
            raise ValueError("Values cannot be negative.")
        return name, price, stock, threshold

    def read_qty(self):
        if self.selected_id is None:
            raise ValueError("Please select a product from the table first.")
        try:
            qty = int(self.qty_var.get())
        except ValueError:
            raise ValueError("Quantity must be a whole number.")
        if qty <= 0:
            raise ValueError("Quantity must be greater than 0.")
        return qty

    # ---------- BUTTON FUNCTIONS ----------
    def add_product(self):
        try:
            name, price, stock, threshold = self.read_form(need_stock=True)
            db.add_product(name, price, stock, threshold)
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        self.clear_form()
        self.refresh_table()
        self.status.config(text=f"Added {name}")

    def update_product(self):
        if self.selected_id is None:
            messagebox.showerror("No product selected", "Select a product to update.")
            return
        try:
            name, price, _, threshold = self.read_form(need_stock=False)
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        db.update_product(self.selected_id, name, price, threshold)
        self.refresh_table()
        self.status.config(text=f"Updated {name}")

    def delete_product(self):
        if self.selected_id is None:
            messagebox.showerror("No product selected", "Select a product to delete.")
            return
        if messagebox.askyesno("Confirm", "Delete this product and its sale/restock records?"):
            db.delete_product(self.selected_id)
            self.clear_form()
            self.refresh_table()
            self.status.config(text="Product deleted")

    def sell_item(self):
        try:
            qty = self.read_qty()
            new_stock, is_low = db.record_sale(self.selected_id, qty)
        except ValueError as e:
            messagebox.showerror("Cannot sell", str(e))
            return
        self.after_transaction(f"Sold {qty}. New stock: {new_stock}", new_stock, is_low)

    def restock_item(self):
        try:
            qty = self.read_qty()
            new_stock, is_low = db.record_restock(self.selected_id, qty)
        except ValueError as e:
            messagebox.showerror("Cannot restock", str(e))
            return
        self.after_transaction(f"Restocked {qty}. New stock: {new_stock}", new_stock, is_low)

    def after_transaction(self, message, new_stock, is_low):
        self.qty_var.set("")
        self.refresh_table()
        self.status.config(text=message)
        if is_low:
            messagebox.showwarning("Low stock alert",
                                   f"Stock is low! Only {new_stock} units left.")