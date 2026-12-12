import tkinter as tk
from tkinter import ttk, messagebox
import db

class LoginFrame(ttk.Frame):
    def __init__(self, app):
        super().__init__(app, padding=40)
        self.app = app
        ttk.Label(self, text="Campus Career Guide", font=("Arial", 20, "bold")).pack(pady=15)
        self.user, self.pw = tk.StringVar(), tk.StringVar()
        ttk.Label(self, text="Username").pack()
        ttk.Entry(self, textvariable=self.user).pack(pady=4)
        ttk.Label(self, text="Password").pack()
        ttk.Entry(self, textvariable=self.pw, show="*").pack(pady=4)
        ttk.Button(self, text="Login", command=self.do_login).pack(pady=8)
        ttk.Button(self, text="Register", command=self.do_register).pack()

    def do_login(self):
        if db.login(self.user.get().strip(), self.pw.get()):
            self.app.show(CompaniesFrame)
        else:
            messagebox.showerror("Error", "Invalid username or password")

    def do_register(self):
        u, p = self.user.get().strip(), self.pw.get()
        if not u or len(p) < 6:
            messagebox.showwarning("Check input", "Username required; password 6+ characters")
        elif db.register(u, p):
            messagebox.showinfo("Done", "Registered. You can log in now.")
        else:
            messagebox.showerror("Error", "Username already exists")

class CompaniesFrame(ttk.Frame):
    def __init__(self, app):
        super().__init__(app, padding=15)
        self.app = app
        ttk.Label(self, text="Select a company", font=("Arial", 16, "bold")).pack(anchor="w")
        self.search = tk.StringVar()
        self.search.trace_add("write", lambda *_: self.load())
        ttk.Entry(self, textvariable=self.search).pack(fill="x", pady=8)
        self.tree = ttk.Treeview(self, columns=("name", "sector"), show="headings")
        self.tree.heading("name", text="Company")
        self.tree.heading("sector", text="Sector")
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", lambda e: self.open())
        bar = ttk.Frame(self); bar.pack(fill="x", pady=8)
        ttk.Button(self, text="View Alumni", command=self.open).pack(side="left")
        ttk.Button(self, text="Logout", command=lambda: app.show(LoginFrame)).pack(side="right")
        self.load()

    def load(self):
        self.tree.delete(*self.tree.get_children())
        for cid, name, sector in db.get_companies(self.search.get().strip()):
            self.tree.insert("", "end", iid=str(cid), values=(name, sector))

    def open(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select", "Pick a company first")
            return
        self.app.show(AlumniFrame, int(sel[0]), self.tree.item(sel[0])["values"][0])

class AlumniFrame(ttk.Frame):
    def __init__(self, app, company_id, company_name):
        super().__init__(app, padding=15)
        ttk.Label(self, text=f"Alumni at {company_name}", font=("Arial", 16, "bold")).pack(anchor="w", pady=6)
        cols = ("Name", "Role", "Batch", "Branch")
        tree = ttk.Treeview(self, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
        tree.pack(fill="both", expand=True)
        rows = db.get_alumni(company_id)
        for r in rows:
            tree.insert("", "end", values=r)
        if not rows:
            ttk.Label(self, text="No alumni recorded yet.").pack(pady=6)
        ttk.Button(self, text="Back", command=lambda: app.show(CompaniesFrame)).pack(pady=8)

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Campus Career Guide")
        self.geometry("640x460")
        self.frame = None
        self.show(LoginFrame)

    def show(self, frame_cls, *args):
        if self.frame:
            self.frame.destroy()
        self.frame = frame_cls(self, *args)
        self.frame.pack(fill="both", expand=True)

if __name__ == "__main__":
    db.init_db()
    App().mainloop()
