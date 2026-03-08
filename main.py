# main.py
"""
Password Vault Application
Simple secure credential manager with Tkinter GUI
Stores data in 'vault.json' (not encrypted in this basic version)
"""

import tkinter as tk
from tkinter import messagebox, ttk
import json
import os
# import pyperclip  # pip install pyperclip   (for copy to clipboard)

# ────────────────────────────────────────────────
#  CONFIG
# ────────────────────────────────────────────────
VAULT_FILE = "vault.json"
MASTER_PASSWORD = "secret123"          # ← Change this or implement better auth

# ────────────────────────────────────────────────
#  DATA HANDLING
# ────────────────────────────────────────────────
def load_vault():
    if not os.path.exists(VAULT_FILE):
        return []
    try:
        with open(VAULT_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to load vault:\n{e}")
        return []

def save_vault(data):
    try:
        with open(VAULT_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        messagebox.showerror("Error", f"Failed to save vault:\n{e}")

# ────────────────────────────────────────────────
#  GUI APPLICATION
# ────────────────────────────────────────────────
class PasswordVaultApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Password Vault")
        self.root.geometry("780x520")
        self.root.resizable(False, False)

        self.credentials = load_vault()

        # ── Master Password Check ───────────────────────────────────────
        self.show_master_password_screen()

    def show_master_password_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        frame = tk.Frame(self.root, padx=40, pady=60)
        frame.pack(expand=True)

        tk.Label(frame, text="Password Vault", font=("Helvetica", 20, "bold")).pack(pady=20)

        tk.Label(frame, text="Enter Master Password:", font=("Helvetica", 12)).pack()
        self.master_entry = tk.Entry(frame, show="*", width=30, font=("Helvetica", 12))
        self.master_entry.pack(pady=10)
        self.master_entry.focus()

        tk.Button(
            frame,
            text="Unlock Vault",
            font=("Helvetica", 11, "bold"),
            bg="#4CAF50",
            fg="white",
            width=20,
            command=self.check_master_password
        ).pack(pady=20)

        self.root.bind("<Return>", lambda event: self.check_master_password())

    def check_master_password(self):
        entered = self.master_entry.get().strip()
        if entered == MASTER_PASSWORD:
            self.show_main_vault_screen()
        else:
            messagebox.showerror("Access Denied", "Incorrect master password.")
]            self.master_entry.delete(0, tk.END)

    def show_main_vault_screen(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        # ── Top frame ───────────────────────────────────────────────────
        top_frame = tk.Frame(self.root, padx=15, pady=10)
        top_frame.pack(fill="x")

        tk.Label(top_frame, text="My Password Vault", font=("Helvetica", 16, "bold")).pack(side="left", padx=10)

        tk.Button(
            top_frame,
            text="+ Add New",
            font=("Helvetica", 10, "bold"),
            bg="#2196F3",
            fg="white",
            command=self.show_add_window
        ).pack(side="right", padx=10)

        # ── Treeview (credentials list) ─────────────────────────────────
        columns = ("website", "username", "password")
        self.tree = ttk.Treeview(self.root, columns=columns, show="headings", height=15)
        self.tree.heading("website", text="Website / Service")
        self.tree.heading("username", text="Username / Email")
        self.tree.heading("password", text="Password")

        self.tree.column("website", width=280, anchor="w")
        self.tree.column("username", width=260, anchor="w")
        self.tree.column("password", width=200, anchor="w")

        self.tree.pack(fill="both", expand=True, padx=15, pady=10)

        # Scrollbar
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")

        self.refresh_treeview()

        # ── Buttons bottom ──────────────────────────────────────────────
        btn_frame = tk.Frame(self.root, pady=10)
        btn_frame.pack(fill="x")

        tk.Button(btn_frame, text="Copy Password", command=self.copy_selected_password).pack(side="left", padx=20)
        tk.Button(btn_frame, text="Delete Selected", bg="#f44336", fg="white", command=self.delete_selected).pack(side="right", padx=20)

    def refresh_treeview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for cred in self.credentials:
            self.tree.insert("", "end", values=(
                cred.get("website", ""),
                cred.get("username", ""),
                "••••••••" if cred.get("password") else ""
            ))

    def show_add_window(self):
        add_win = tk.Toplevel(self.root)
        add_win.title("Add New Credential")
        add_win.geometry("480x340")
        add_win.resizable(False, False)

        frame = tk.Frame(add_win, padx=30, pady=30)
        frame.pack(expand=True)

        entries = {}
        for label_text, key in [
            ("Website / Service:", "website"),
            ("Username / Email:", "username"),
            ("Password:", "password")
        ]:
            tk.Label(frame, text=label_text, font=("Helvetica", 11)).pack(anchor="w")
            entry = tk.Entry(frame, width=45, font=("Helvetica", 11))
            entry.pack(pady=4)
            entries[key] = entry

        def save_new():
            website = entries["website"].get().strip()
            username = entries["username"].get().strip()
            password = entries["password"].get().strip()

            if not website or not username or not password:
                messagebox.showwarning("Missing fields", "All fields are required.")
                return

            self.credentials.append({
                "website": website,
                "username": username,
                "password": password
            })
            save_vault(self.credentials)
            self.refresh_treeview()
            add_win.destroy()
            messagebox.showinfo("Success", "Credential saved successfully.")

        tk.Button(
            frame,
            text="Save Credential",
            font=("Helvetica", 11, "bold"),
            bg="#4CAF50",
            fg="white",
            width=20,
            command=save_new
        ).pack(pady=25)

    def copy_selected_password(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Please select an entry first.")
            return

        index = self.tree.index(selected[0])
        password = self.credentials[index].get("password", "")
        # if password:
        #     pyperclip.copy(password)
        #     messagebox.showinfo("Copied", "Password copied to clipboard.")
        # else:
        #     messagebox.showwarning("No password", "No password found for this entry.")

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("No selection", "Please select an entry to delete.")
            return

        if not messagebox.askyesno("Confirm Delete", "Delete this credential permanently?"):
            return

        index = self.tree.index(selected[0])
        del self.credentials[index]
        save_vault(self.credentials)
        self.refresh_treeview()
        messagebox.showinfo("Deleted", "Credential removed.")

# ────────────────────────────────────────────────
#  START APPLICATION
# ────────────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = PasswordVaultApp(root)

    root.mainloop()
