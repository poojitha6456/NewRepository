import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import sqlite3
import os
import csv
import re

DB_FILE = "bank_applications.db"

class LoginSystem(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bank System")
        self.geometry("1000x700")
        self.conn = sqlite3.connect(DB_FILE)
        self.cursor = self.conn.cursor()
        self.create_user_table()
        self.frames = {}

        # Only LoginScreen and RegisterScreen are initialized
        for F in (LoginScreen, RegisterScreen, ManagerApp, UserApp):
            frame = F(self)
            self.frames[F] = frame
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Show only the login screen at start
        self.show_frame(LoginScreen)

    def create_user_table(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                username TEXT PRIMARY KEY,
                password TEXT,
                user_type TEXT DEFAULT 'user'
            )
        ''')
        self.conn.commit()

    def show_frame(self, container):
        frame = self.frames[container]
        frame.tkraise()
        if container == ManagerApp:
            frame.load_admin_data()
        elif container == UserApp:
            frame.load_user_data()

    def authenticate(self, username, password):
        self.cursor.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        return self.cursor.fetchone()

    def register_user(self, username, password, user_type='user'):
        try:
            self.cursor.execute("INSERT INTO users (username, password, user_type) VALUES (?, ?, ?)", (username, password, user_type))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False


class LoginScreen(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.captcha_value = "ndpZp"  # Example static captcha
        self.captcha_type = tk.StringVar(value="image")
        self.password_shown = False

        # Bank Header (generic)
        header = ttk.Frame(self)
        header.pack(fill="x", pady=(10, 0))
        ttk.Label(header, text="BANK", font=("Arial", 24, "bold"), foreground="#1e3a8a").pack(side="left", padx=10)
        ttk.Label(header, text="Bank Login", font=("Arial", 18, "bold"), foreground="#1e3a8a").pack(side="left", padx=10)

        # Login Box
        login_box = ttk.Frame(self, relief="solid", borderwidth=1, padding=20)
        login_box.pack(pady=30)

        ttk.Label(login_box, text="Login", font=("Arial", 16, "bold"), foreground="#1e3a8a").grid(row=0, column=0, columnspan=3, pady=(0, 10))

        ttk.Label(login_box, text="User Name *").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        self.username = tk.StringVar()
        ttk.Entry(login_box, textvariable=self.username, width=30).grid(row=1, column=1, columnspan=2, pady=5, sticky="w")

        ttk.Label(login_box, text="Password *").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        self.password = tk.StringVar()
        self.password_entry = ttk.Entry(login_box, textvariable=self.password, show="*", width=30)
        self.password_entry.grid(row=2, column=1, pady=5, sticky="w")
        self.toggle_btn = ttk.Button(login_box, text="Show", width=7, command=self.toggle_password)
        self.toggle_btn.grid(row=2, column=2, padx=5)

        ttk.Label(login_box, text="Enter the text as shown in the image *").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        self.captcha_input = tk.StringVar()
        ttk.Entry(login_box, textvariable=self.captcha_input, width=30).grid(row=3, column=1, columnspan=2, pady=5, sticky="w")

        # Captcha image placeholder
        ttk.Label(login_box, text=self.captcha_value, font=("Courier", 16, "bold"), background="#f0f0f0", borderwidth=1, relief="solid", width=10).grid(row=4, column=1, sticky="w", pady=5)

        # Captcha type selection
        ttk.Label(login_box, text="Select one of the Captcha options").grid(row=5, column=0, sticky="e", pady=5, padx=5)
        captcha_type_frame = ttk.Frame(login_box)
        captcha_type_frame.grid(row=5, column=1, columnspan=2, sticky="w")
        ttk.Radiobutton(captcha_type_frame, text="Image Captcha", variable=self.captcha_type, value="image").pack(side="left")
        ttk.Radiobutton(captcha_type_frame, text="Audio Captcha", variable=self.captcha_type, value="audio").pack(side="left", padx=10)

        # Buttons
        btn_frame = ttk.Frame(login_box)
        btn_frame.grid(row=6, column=0, columnspan=3, pady=10)
        ttk.Button(btn_frame, text="Submit", command=self.login).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Reset", command=self.reset_form).pack(side="left", padx=10)

        # Registration link
        reg_frame = ttk.Frame(self)
        reg_frame.pack()
        ttk.Label(reg_frame, text="New User? ").pack(side="left")
        reg_link = ttk.Label(reg_frame, text="Register Here", foreground="#1e3a8a", cursor="hand2", font=("Arial", 10, "underline"))
        reg_link.pack(side="left")
        reg_link.bind("<Button-1>", lambda e: master.show_frame(RegisterScreen))

        # Info/Warning notes
        notes = ttk.Frame(self)
        notes.pack(pady=10)
        ttk.Label(notes, text="* Mandatory fields are marked with an asterisk (*)", font=("Arial", 9)).pack(anchor="w")
        ttk.Label(notes, text="Do not provide your username and password anywhere other than this page", font=("Arial", 9)).pack(anchor="w")
        ttk.Label(notes, text="Your user name and password are highly confidential. Never part with them. The bank will never ask for this information.", font=("Arial", 9)).pack(anchor="w")

        # Footer
        footer = ttk.Frame(self)
        footer.pack(side="bottom", fill="x", pady=10)
        ttk.Label(footer, text="© Copyright OnlineBank", font=("Arial", 8), foreground="gray").pack(side="left", padx=10)
        ttk.Label(footer, text="Privacy Statement | Terms of Use", font=("Arial", 8), foreground="gray").pack(side="right", padx=10)
    

    def toggle_password(self):
        if self.password_entry.cget('show') == '':
            self.password_entry.config(show='*')
            self.toggle_btn.config(text="Show")
        else:
            self.password_entry.config(show='')
            self.toggle_btn.config(text="Hide")

    def reset_form(self):
        self.username.set("")
        self.password.set("")
        self.captcha_input.set("")
        self.captcha_type.set("image")
        self.password_entry.config(show='*')
        self.toggle_btn.config(text="Show")

    def login(self):
        u = self.username.get().strip()
        p = self.password.get().strip()
        captcha = self.captcha_input.get().strip()
        if not u or not p or not captcha:
            messagebox.showerror("Login Failed", "All fields are required.")
            return
        if captcha != self.captcha_value:
            messagebox.showerror("Login Failed", "Incorrect captcha.")
            return
        user_data = self.master.authenticate(u, p)
        if user_data:
            user_type = user_data[2] if len(user_data) > 2 else 'user'
            messagebox.showinfo("Welcome", f"Logged in as {u} ({user_type})")
            if user_type == 'manager':
                self.master.show_frame(ManagerApp)
            else:
                self.master.show_frame(UserApp)
        else:
            messagebox.showerror("Login Failed", "Invalid credentials")


class RegisterScreen(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.username = tk.StringVar()
        self.password = tk.StringVar()
        self.user_type = tk.StringVar(value="user")
        self.password_shown = False

        # Bank Header (generic)
        header = ttk.Frame(self)
        header.pack(fill="x", pady=(10, 0))
        ttk.Label(header, text="BANK", font=("Arial", 24, "bold"), foreground="#1e3a8a").pack(side="left", padx=10)
        ttk.Label(header, text="New User Registration", font=("Arial", 18, "bold"), foreground="#1e3a8a").pack(side="left", padx=10)

        # Registration Box
        reg_box = ttk.Frame(self, relief="solid", borderwidth=1, padding=20)
        reg_box.pack(pady=30)

        ttk.Label(reg_box, text="Registration", font=("Arial", 16, "bold"), foreground="#1e3a8a").grid(row=0, column=0, columnspan=3, pady=(0, 10))

        ttk.Label(reg_box, text="Username *").grid(row=1, column=0, sticky="e", pady=5, padx=5)
        ttk.Entry(reg_box, textvariable=self.username, width=30).grid(row=1, column=1, columnspan=2, pady=5, sticky="w")

        ttk.Label(reg_box, text="Password *").grid(row=2, column=0, sticky="e", pady=5, padx=5)
        self.password_entry = ttk.Entry(reg_box, textvariable=self.password, show="*", width=30)
        self.password_entry.grid(row=2, column=1, pady=5, sticky="w")
        self.toggle_btn = ttk.Button(reg_box, text="Show", width=7, command=self.toggle_password)
        self.toggle_btn.grid(row=2, column=2, padx=5)

        ttk.Label(reg_box, text="User Type *").grid(row=3, column=0, sticky="e", pady=5, padx=5)
        user_type_frame = ttk.Frame(reg_box)
        user_type_frame.grid(row=3, column=1, columnspan=2, sticky="w")
        ttk.Radiobutton(user_type_frame, text="User", variable=self.user_type, value="user").pack(side="left")
        ttk.Radiobutton(user_type_frame, text="Manager", variable=self.user_type, value="manager").pack(side="left", padx=10)

        # Buttons
        btn_frame = ttk.Frame(reg_box)
        btn_frame.grid(row=4, column=0, columnspan=3, pady=10)
        ttk.Button(btn_frame, text="Register", command=self.register).pack(side="left", padx=10)
        ttk.Button(btn_frame, text="Reset", command=self.reset_form).pack(side="left", padx=10)

        # Login link
        login_frame = ttk.Frame(self)
        login_frame.pack()
        ttk.Label(login_frame, text="Already have an account? ").pack(side="left")
        login_link = ttk.Label(login_frame, text="Login Here", foreground="#1e3a8a", cursor="hand2", font=("Arial", 10, "underline"))
        login_link.pack(side="left")
        login_link.bind("<Button-1>", lambda e: master.show_frame(LoginScreen))

        # Info/Warning notes
        notes = ttk.Frame(self)
        notes.pack(pady=10)
        ttk.Label(notes, text="* Mandatory fields are marked with an asterisk (*)", font=("Arial", 9)).pack(anchor="w")
        ttk.Label(notes, text="Password must be at least 8 characters long with letters, numbers, and symbols", font=("Arial", 9)).pack(anchor="w")
        ttk.Label(notes, text="Your registration information is secure and will be used for account access", font=("Arial", 9)).pack(anchor="w")

        # Footer
        footer = ttk.Frame(self)
        footer.pack(side="bottom", fill="x", pady=10)
        ttk.Label(footer, text="© Copyright OnlineBank", font=("Arial", 8), foreground="gray").pack(side="left", padx=10)
        ttk.Label(footer, text="Privacy Statement | Terms of Use", font=("Arial", 8), foreground="gray").pack(side="right", padx=10)

    def toggle_password(self):
        if self.password_entry.cget('show') == '':
            self.password_entry.config(show='*')
            self.toggle_btn.config(text="Show")
        else:
            self.password_entry.config(show='')
            self.toggle_btn.config(text="Hide")

    def reset_form(self):
        self.username.set("")
        self.password.set("")
        self.user_type.set("user")
        self.password_entry.config(show='*')
        self.toggle_btn.config(text="Show")

    def register(self):
        u, p = self.username.get().strip(), self.password.get().strip()
        user_type = self.user_type.get()
        
        if not u or not p:
            messagebox.showerror("Error", "All fields are required")
            return
        if not self.is_strong_password(p):
            messagebox.showerror("Weak Password", 
                                 "Password must be at least 8 characters long,\n"
                                 "and include at least one letter, one number, and one symbol.")
            return
        if self.master.register_user(u, p, user_type):
            messagebox.showinfo("Success", "Registered successfully! Please log in.")
            self.master.show_frame(LoginScreen)
        else:
            messagebox.showerror("Error", "Username already exists")

    def is_strong_password(self, password):
        return (
            len(password) >= 8 and
            re.search(r"[A-Za-z]", password) and
            re.search(r"\d", password) and
            re.search(r"[^\w\s]", password)
        )


class ManagerApp(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.conn = master.conn
        self.cursor = master.cursor
        self.create_db()

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.admin_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.admin_frame, text="Admin Dashboard")

        self.create_admin_dashboard()

    def create_db(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT,
                dob TEXT,
                gender TEXT,
                nationality TEXT,
                marital_status TEXT,
                residential_address TEXT,
                permanent_address TEXT,
                phone TEXT,
                email TEXT,
                id_type TEXT,
                id_number TEXT,
                tax_id TEXT,
                employment_status TEXT,
                employer_name TEXT,
                employer_address TEXT,
                position TEXT,
                annual_income TEXT,
                employment_duration TEXT,
                account_type TEXT,
                currency_preference TEXT,
                initial_deposit INTEGER,
                other_bank_accounts TEXT,
                current_liabilities TEXT,
                assets TEXT,
                source_of_funds TEXT,
                nominee_full_name TEXT,
                nominee_relationship TEXT,
                nominee_address TEXT,
                nominee_contact TEXT,
                nominee_id_details TEXT,
                consent INTEGER,
                signature TEXT,
                date TEXT,
                id_proof TEXT,
                address_proof TEXT,
                income_proof TEXT,
                status TEXT DEFAULT 'Pending'
            )
        ''')
        self.conn.commit()

    def create_admin_dashboard(self):
        top_frame = ttk.Frame(self.admin_frame)
        top_frame.pack(fill="x", pady=5)

        ttk.Label(top_frame, text="Manager Dashboard - Bank Applications", font=("Arial", 16, "bold")).pack(side="left", padx=10)

        ttk.Button(top_frame, text="Export to CSV", command=self.export_to_csv).pack(side="left", padx=5)
        ttk.Button(top_frame, text="Logout", command=lambda: self.master.show_frame(LoginScreen)).pack(side="right", padx=10)

        # Treeview for applications
        self.tree = ttk.Treeview(self.admin_frame, columns=(
            "ID", "Full Name", "DOB", "Gender", "Phone", "Email", "Account Type", "Initial Deposit", "Status"
        ), show="headings")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        for col in self.tree["columns"]:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")

        self.tree.bind("<Double-1>", self.show_details)

        # Status update frame
        status_frame = ttk.Frame(self.admin_frame)
        status_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(status_frame, text="Update Status:").pack(side="left", padx=5)
        self.status_var = tk.StringVar(value="Approved")
        status_combo = ttk.Combobox(status_frame, textvariable=self.status_var, values=["Pending", "Approved", "Rejected"], state="readonly")
        status_combo.pack(side="left", padx=5)
        ttk.Button(status_frame, text="Update Status", command=self.update_status).pack(side="left", padx=5)

    def load_admin_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        self.cursor.execute("SELECT id, full_name, dob, gender, phone, email, account_type, initial_deposit, status FROM applications")
        for row in self.cursor.fetchall():
            self.tree.insert("", tk.END, values=row)

    def show_details(self, event):
        selected = self.tree.focus()
        if not selected:
            return
        data = self.tree.item(selected, "values")
        app_id = data[0]

        # Fetch all application details
        self.cursor.execute("SELECT * FROM applications WHERE id=?", (app_id,))
        record = self.cursor.fetchone()
        if not record:
            return

        cols = [desc[0] for desc in self.cursor.description]
        details = dict(zip(cols, record))

        detail_win = tk.Toplevel(self)
        detail_win.title(f"Application Details - ID {app_id}")
        detail_win.geometry("700x600")
        detail_win.grab_set()

        txt = scrolledtext.ScrolledText(detail_win, wrap=tk.WORD)
        txt.pack(fill="both", expand=True)

        for key, val in details.items():
            txt.insert(tk.END, f"{key}: {val}\n\n")
        txt.config(state="disabled")

    def update_status(self):
        selected = self.tree.focus()
        if not selected:
            messagebox.showwarning("Warning", "Please select an application first")
            return
        
        data = self.tree.item(selected, "values")
        app_id = data[0]
        new_status = self.status_var.get()
        
        try:
            self.cursor.execute("UPDATE applications SET status=? WHERE id=?", (new_status, app_id))
            self.conn.commit()
            messagebox.showinfo("Success", f"Status updated to {new_status}")
            self.load_admin_data()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def export_to_csv(self):
        filename = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files","*.csv")])
        if not filename:
            return

        try:
            self.cursor.execute("SELECT * FROM applications")
            rows = self.cursor.fetchall()
            cols = [desc[0] for desc in self.cursor.description]

            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(cols)
                writer.writerows(rows)
            messagebox.showinfo("Export Successful", f"Data exported to {filename}")
        except Exception as e:
            messagebox.showerror("Export Error", str(e))


class UserApp(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.conn = master.conn
        self.cursor = master.cursor
        self.create_db()

        self.files = {"ID Proof": "", "Address Proof": "", "Income Proof": ""}
        self.consent_var = tk.IntVar()
        self.entries = {}

        # Create main container
        self.main_container = ttk.Frame(self)
        self.main_container.pack(fill="both", expand=True)

        # Create initial screen
        self.create_initial_screen()

    def create_db(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT,
                dob TEXT,
                gender TEXT,
                nationality TEXT,
                marital_status TEXT,
                residential_address TEXT,
                permanent_address TEXT,
                phone TEXT,
                email TEXT,
                id_type TEXT,
                id_number TEXT,
                tax_id TEXT,
                employment_status TEXT,
                employer_name TEXT,
                employer_address TEXT,
                position TEXT,
                annual_income TEXT,
                employment_duration TEXT,
                account_type TEXT,
                currency_preference TEXT,
                initial_deposit INTEGER,
                other_bank_accounts TEXT,
                current_liabilities TEXT,
                assets TEXT,
                source_of_funds TEXT,
                nominee_full_name TEXT,
                nominee_relationship TEXT,
                nominee_address TEXT,
                nominee_contact TEXT,
                nominee_id_details TEXT,
                consent INTEGER,
                signature TEXT,
                date TEXT,
                id_proof TEXT,
                address_proof TEXT,
                income_proof TEXT,
                status TEXT DEFAULT 'Pending'
            )
        ''')
        self.conn.commit()

    def create_initial_screen(self):
        # Clear main container
        for widget in self.main_container.winfo_children():
            widget.destroy()

        # Header
        header_frame = ttk.Frame(self.main_container, style="Header.TFrame")
        header_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Label(header_frame, text="🏦 Welcome to Digital Banking", 
                 font=("Arial", 20, "bold"), foreground="#1e3a8a").pack(pady=10)
        
        # Logout button in header
        ttk.Button(header_frame, text="Logout", 
                  command=lambda: self.master.show_frame(LoginScreen)).pack(side="right", padx=10)

        # Main content with scrollbar
        main_canvas = tk.Canvas(self.main_container)
        scrollbar = ttk.Scrollbar(self.main_container, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )

        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)

        main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Quick Actions Section
        quick_actions_frame = ttk.LabelFrame(scrollable_frame, text="Quick Actions", padding=20)
        quick_actions_frame.pack(fill="x", padx=20, pady=10)

        # Create buttons in a grid layout
        actions_frame = ttk.Frame(quick_actions_frame)
        actions_frame.pack(fill="x")

        # Quick action buttons
        actions = [
            ("📝 New Account Application", self.show_banking_form, "#10b981"),
            ("💰 Deposit Money", self.show_deposit, "#3b82f6"),
            ("💸 Withdraw Money", self.show_withdraw, "#ef4444"),
            ("📊 Check Balance", self.show_balance, "#8b5cf6"),
            ("📋 My Applications", self.show_my_applications, "#f59e0b"),
            ("🔍 Transaction History", self.show_transaction_history, "#06b6d4")
        ]

        for i, (text, command, color) in enumerate(actions):
            btn_frame = ttk.Frame(actions_frame)
            btn_frame.grid(row=i//3, column=i%3, padx=10, pady=10, sticky="ew")
            
            btn = tk.Button(btn_frame, text=text, command=command, 
                          font=("Arial", 12, "bold"), 
                          bg=color, fg="white", 
                          relief="flat", padx=20, pady=15,
                          cursor="hand2")
            btn.pack(fill="both", expand=True)
            
            # Hover effects
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=self.lighten_color(color)))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.config(bg=c))

        # Configure grid weights
        for i in range(3):
            actions_frame.columnconfigure(i, weight=1)
        
        # Advertisements Section
        ads_frame = ttk.LabelFrame(scrollable_frame, text="Special Offers & Updates", padding=20)
        ads_frame.pack(fill="x", padx=20, pady=10)

        # Create scrollable ads
        ads_canvas = tk.Canvas(ads_frame, height=200)
        ads_scrollbar = ttk.Scrollbar(ads_frame, orient="horizontal", command=ads_canvas.xview)
        ads_content_frame = ttk.Frame(ads_canvas)

        ads_canvas.configure(xscrollcommand=ads_scrollbar.set)
        ads_canvas.create_window((0, 0), window=ads_content_frame, anchor="nw")

        # Sample advertisements
        ads = [
            {
                "title": "🎯 Special Fixed Deposit Rates",
                "description": "Get up to 7.5% interest on 1-year FDs. Limited time offer!",
                "color": "#ff6b6b",
                "icon": "💰"
            },
            {
                "title": "🏠 Home Loan Special",
                "description": "Lowest interest rates starting from 8.4% p.a. Apply now!",
                "color": "#4ecdc4",
                "icon": "🏠"
            },
            {
                "title": "🚗 Car Loan Festival",
                "description": "Zero processing fee on car loans. Drive home your dream car!",
                "color": "#45b7d1",
                "icon": "🚗"
            },
            {
                "title": "💳 Credit Card Bonanza",
                "description": "Get 10,000 reward points on new credit card applications!",
                "color": "#96ceb4",
                "icon": "💳"
            },
            {
                "title": "📱 Digital Banking Rewards",
                "description": "Earn cashback on digital transactions. Go digital, earn more!",
                "color": "#feca57",
                "icon": "📱"
            }
        ]

        for i, ad in enumerate(ads):
            ad_frame = ttk.Frame(ads_content_frame, relief="solid", borderwidth=2)
            ad_frame.pack(side="left", padx=10, pady=5, fill="both", expand=True)
            
            # Ad content
            content_frame = ttk.Frame(ad_frame)
            content_frame.pack(fill="both", expand=True, padx=15, pady=15)
            
            ttk.Label(content_frame, text=ad["icon"], font=("Arial", 24)).pack()
            ttk.Label(content_frame, text=ad["title"], 
                     font=("Arial", 14, "bold"), foreground=ad["color"]).pack(pady=5)
            ttk.Label(content_frame, text=ad["description"], 
                     font=("Arial", 10), wraplength=200, justify="center").pack()
            
            # Apply button
            ttk.Button(content_frame, text="Apply Now", 
                      command=lambda a=ad: self.show_ad_details(a)).pack(pady=10)

        ads_canvas.pack(fill="x", pady=10)
        ads_scrollbar.pack(fill="x")

        # Update scroll region for ads
        ads_content_frame.update_idletasks()
        ads_canvas.configure(scrollregion=ads_canvas.bbox("all"))

        # Recent Transactions Section
        recent_frame = ttk.LabelFrame(scrollable_frame, text="Recent Activities", padding=20)
        recent_frame.pack(fill="x", padx=20, pady=10)

        # Sample recent activities
        activities = [
            ("💰 Deposit", "₹10,000", "2024-01-15", "Success"),
            ("💸 Withdrawal", "₹5,000", "2024-01-14", "Success"),
            ("📝 Application", "New Account", "2024-01-13", "Pending"),
            ("💰 Deposit", "₹15,000", "2024-01-12", "Success")
        ]

        for activity in activities:
            activity_frame = ttk.Frame(recent_frame)
            activity_frame.pack(fill="x", pady=5)
            
            ttk.Label(activity_frame, text=activity[0], font=("Arial", 12, "bold")).pack(side="left")
            ttk.Label(activity_frame, text=activity[1], font=("Arial", 12)).pack(side="right")
            ttk.Label(activity_frame, text=activity[2], font=("Arial", 10), foreground="gray").pack(side="right", padx=10)
            ttk.Label(activity_frame, text=activity[3], font=("Arial", 10), 
                     foreground="green" if activity[3] == "Success" else "orange").pack(side="right", padx=10)

        # Footer
        footer_frame = ttk.Frame(scrollable_frame)
        footer_frame.pack(fill="x", padx=20, pady=20)
        
        ttk.Label(footer_frame, text="24/7 Customer Support: 1800-123-4567", 
                 font=("Arial", 10), foreground="gray").pack()
        ttk.Label(footer_frame, text="© 2024 Digital Banking. All rights reserved.", 
                 font=("Arial", 8), foreground="gray").pack()
      


   

   

    def lighten_color(self, color):
        # Simple color lightening for hover effects
        colors = {
            "#10b981": "#34d399",
            "#3b82f6": "#60a5fa",
            "#ef4444": "#f87171",
            "#8b5cf6": "#a78bfa",
            "#f59e0b": "#fbbf24",
            "#06b6d4": "#22d3ee"
        }
        return colors.get(color, color)

    def show_ad_details(self, ad):
        detail_window = tk.Toplevel(self)
        detail_window.title(f"Offer Details - {ad['title']}")
        detail_window.geometry("400x300")
        detail_window.grab_set()
        
        ttk.Label(detail_window, text=ad["icon"], font=("Arial", 48)).pack(pady=20)
        ttk.Label(detail_window, text=ad["title"], font=("Arial", 18, "bold")).pack(pady=10)
        ttk.Label(detail_window, text=ad["description"], font=("Arial", 12), wraplength=350).pack(pady=10)
        ttk.Label(detail_window, text="Terms and conditions apply. Contact our branch for more details.", 
                 font=("Arial", 10), foreground="gray", wraplength=350).pack(pady=20)
        
        ttk.Button(detail_window, text="Contact Branch", 
                  command=lambda: messagebox.showinfo("Contact", "Please visit your nearest branch or call 1800-123-4567")).pack()

    def show_banking_form(self):
        self.create_form_screen()

    def show_deposit(self):
        self.create_bank_function_screen("deposit")

    def show_withdraw(self):
        self.create_bank_function_screen("withdraw")

    def show_balance(self):
        self.create_bank_function_screen("balance")

    def show_my_applications(self):
        self.create_applications_screen()

    def show_transaction_history(self):
        self.create_transaction_history_screen()

    def create_form_screen(self):
        # Clear main container
        for widget in self.main_container.winfo_children():
            widget.destroy()

        # Header with back button
        header_frame = ttk.Frame(self.main_container)
        header_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Button(header_frame, text="← Back to Home", 
                  command=self.create_initial_screen).pack(side="left", padx=10)
        ttk.Label(header_frame, text="📝 New Account Application", 
                 font=("Arial", 18, "bold")).pack(side="left", padx=20)
        ttk.Button(header_frame, text="Logout", 
                  command=lambda: self.master.show_frame(LoginScreen)).pack(side="right", padx=10)

        # Create the form
        self.create_form()

    def create_bank_function_screen(self, function_type):
        # Clear main container
        for widget in self.main_container.winfo_children():
            widget.destroy()

        # Header with back button
        header_frame = ttk.Frame(self.main_container)
        header_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Button(header_frame, text="← Back to Home", 
                  command=self.create_initial_screen).pack(side="left", padx=10)
        
        titles = {
            "deposit": "💰 Deposit Money",
            "withdraw": "💸 Withdraw Money", 
            "balance": "📊 Check Balance"
        }
        ttk.Label(header_frame, text=titles.get(function_type, "Bank Function"), 
                 font=("Arial", 18, "bold")).pack(side="left", padx=20)
        ttk.Button(header_frame, text="Logout", 
                  command=lambda: self.master.show_frame(LoginScreen)).pack(side="right", padx=10)

        # Create the bank function
        self.create_bank_function(function_type)

    def create_applications_screen(self):
        # Clear main container
        for widget in self.main_container.winfo_children():
            widget.destroy()

        # Header with back button
        header_frame = ttk.Frame(self.main_container)
        header_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Button(header_frame, text="← Back to Home", bg="green",fg="white",
                  command=self.create_initial_screen).pack(side="left", padx=10)
        ttk.Label(header_frame, text="📋 My Applications", 
                 font=("Arial", 18, "bold")).pack(side="left", padx=20)
        ttk.Button(header_frame, text="Logout",bg="green" ,fg="white",
                  command=lambda: self.master.show_frame(LoginScreen)).pack(side="right", padx=10)

        # Applications list
        content_frame = ttk.Frame(self.main_container)
        content_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Get user's applications (for demo, showing all)
        self.cursor.execute("SELECT id, full_name, account_type, initial_deposit, status, date FROM applications ORDER BY id DESC")
        applications = self.cursor.fetchall()

        if not applications:
            ttk.Label(content_frame, text="No applications found. Submit a new application!", 
                     font=("Arial", 14)).pack(pady=50)
        else:
            for app in applications:
                app_frame = ttk.LabelFrame(content_frame, text=f"Application #{app[0]}", padding=15)
                app_frame.pack(fill="x", pady=5)
                
                ttk.Label(app_frame, text=f"Name: {app[1]}", font=("Arial", 12, "bold")).pack(anchor="w")
                ttk.Label(app_frame, text=f"Account Type: {app[2]}", font=("Arial", 11)).pack(anchor="w")
                ttk.Label(app_frame, text=f"Initial Deposit: ₹{app[3]}", font=("Arial", 11)).pack(anchor="w")
                ttk.Label(app_frame, text=f"Status: {app[4]}", 
                         font=("Arial", 11), 
                         foreground="green" if app[4] == "Approved" else "orange" if app[4] == "Pending" else "red").pack(anchor="w")
                ttk.Label(app_frame, text=f"Date: {app[5]}", font=("Arial", 10), foreground="gray").pack(anchor="w")

    def create_transaction_history_screen(self):
        # Clear main container
        for widget in self.main_container.winfo_children():
            widget.destroy()

        # Header with back button
        header_frame = ttk.Frame(self.main_container)
        header_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Button(header_frame, text="← Back to Home", 
                  command=self.create_initial_screen).pack(side="left", padx=10)
        ttk.Label(header_frame, text="🔍 Transaction History", 
                 font=("Arial", 18, "bold")).pack(side="left", padx=20)
        ttk.Button(header_frame, text="Logout",
                  command=lambda: self.master.show_frame(LoginScreen)).pack(side="right", padx=10)

        # Transaction history
        content_frame = ttk.Frame(self.main_container)
        content_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Sample transaction history (in real app, this would come from database)
        transactions = [
            ("2024-01-15 14:30", "Deposit", "₹10,000", "Success"),
            ("2024-01-14 11:20", "Withdrawal", "₹5,000", "Success"),
            ("2024-01-13 16:45", "Deposit", "₹15,000", "Success"),
            ("2024-01-12 09:15", "Withdrawal", "₹2,000", "Success"),
            ("2024-01-11 13:30", "Deposit", "₹8,000", "Success")
        ]

        for trans in transactions:
            trans_frame = ttk.Frame(content_frame)
            trans_frame.pack(fill="x", pady=5)
            
            ttk.Label(trans_frame, text=trans[0], font=("Arial", 10), foreground="gray").pack(side="left")
            ttk.Label(trans_frame, text=trans[1], font=("Arial", 12, "bold")).pack(side="left", padx=20)
            ttk.Label(trans_frame, text=trans[2], font=("Arial", 12)).pack(side="right")
            ttk.Label(trans_frame, text=trans[3], font=("Arial", 10), 
                     foreground="green" if trans[3] == "Success" else "red").pack(side="right", padx=10)

    def create_form(self):
        container = ttk.Frame(self.main_container)
        container.pack(fill="both", expand=True)

        canvas = tk.Canvas(container)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def create_label_entry(frame, text, row, col, width=30):
            ttk.Label(frame, text=text).grid(row=row, column=col*2, sticky="e", padx=5, pady=4)
            ent = ttk.Entry(frame, width=width)
            ent.grid(row=row, column=col*2+1, sticky="w", padx=5, pady=4)
            return ent

        def create_label_combobox(frame, text, row, col, values, width=28):
            ttk.Label(frame, text=text).grid(row=row, column=col*2, sticky="e", padx=5, pady=4)
            cb = ttk.Combobox(frame, values=values, state="readonly", width=width)
            cb.grid(row=row, column=col*2+1, sticky="w", padx=5, pady=4)
            return cb

        # Personal Information
        ttk.Label(scrollable_frame, text="Personal Information", font=("Arial", 16, "bold")).grid(row=0, column=0, columnspan=4, sticky="w", pady=10)

        self.entries["Full Name"] = create_label_entry(scrollable_frame, "Full Name **:", 1, 0)
        self.entries["Date of Birth"] = create_label_entry(scrollable_frame, "Date of Birth ** (DD/MM/YYYY):", 1, 1)
        self.entries["Gender"] = create_label_combobox(scrollable_frame, "Gender**:", 2, 0, ["Male", "Female", "Other"])
        self.entries["Nationality"] = create_label_entry(scrollable_frame, "Nationality**:", 2, 1)
        self.entries["Marital Status"] = create_label_combobox(scrollable_frame, "Marital Status**:", 3, 0, ["Single", "Married", "Divorced", "Widowed"])

        ttk.Label(scrollable_frame, text="Residential Address**:").grid(row=4, column=0, sticky="ne", padx=5, pady=4)
        self.entries["Residential Address"] = scrolledtext.ScrolledText(scrollable_frame, width=40, height=3)
        self.entries["Residential Address"].grid(row=4, column=1, sticky="w", padx=5, pady=4)

        ttk.Label(scrollable_frame, text="Permanent Address**:").grid(row=4, column=2, sticky="ne", padx=5, pady=4)
        self.entries["Permanent Address"] = scrolledtext.ScrolledText(scrollable_frame, width=40, height=3)
        self.entries["Permanent Address"].grid(row=4, column=3, sticky="w", padx=5, pady=4)

        self.entries["Phone Number"] = create_label_entry(scrollable_frame, "Phone Number **:", 5, 0)
        self.entries["Email"] = create_label_entry(scrollable_frame, "Email Address **:", 5, 1)

        # Identification
        ttk.Label(scrollable_frame, text="Identification", font=("Arial", 16, "bold")).grid(row=6, column=0, columnspan=4, sticky="w", pady=10)
        self.entries["ID Type"] = create_label_combobox(scrollable_frame, "ID Type:", 7, 0, ["Passport", "Driver's License", "National ID Card", "Other"])
        self.entries["ID Number"] = create_label_entry(scrollable_frame, "ID Number **:", 7, 1)
        self.entries["Tax Identification Number"] = create_label_entry(scrollable_frame, "Tax Identification Number:", 8, 0)

        # Employment Information
        ttk.Label(scrollable_frame, text="Employment Information", font=("Arial", 16, "bold")).grid(row=9, column=0, columnspan=4, sticky="w", pady=10)
        self.entries["Employment Status"] = create_label_combobox(scrollable_frame, "Employment Status**:", 10, 0, ["Employed", "Self-employed", "Unemployed", "Student", "Retired"])
        self.entries["Employer Name"] = create_label_entry(scrollable_frame, "Employer Name:", 10, 1)
        self.entries["Employer Address"] = create_label_entry(scrollable_frame, "Employer Address:", 11, 0)
        self.entries["Position"] = create_label_entry(scrollable_frame, "Position:", 11, 1)
        self.entries["Annual Income"] = create_label_entry(scrollable_frame, "Annual Income:", 12, 0)
        self.entries["Employment Duration"] = create_label_entry(scrollable_frame, "Employment Duration:", 12, 1)

        # Account Details
        ttk.Label(scrollable_frame, text="Account Details", font=("Arial", 16, "bold")).grid(row=13, column=0, columnspan=4, sticky="w", pady=10)
        self.entries["Account Type"] = create_label_combobox(scrollable_frame, "Account Type**:", 14, 0, ["Savings", "Checking", "Fixed Deposit"])
        self.entries["Currency Preference"] = create_label_combobox(scrollable_frame, "Currency Preference **:", 14, 1, ["USD", "EUR", "GBP", "INR", "Other"])
        self.entries["Initial Deposit"] = create_label_entry(scrollable_frame, "Initial Deposit Amount**:", 15, 0)

        # Additional Financial Info
        ttk.Label(scrollable_frame, text="Additional Financial Information", font=("Arial", 16, "bold")).grid(row=16, column=0, columnspan=4, sticky="w", pady=10)
        self.entries["Other Bank Accounts"] = create_label_entry(scrollable_frame, "Other Bank Accounts:", 17, 0)
        self.entries["Current Liabilities"] = create_label_entry(scrollable_frame, "Current Liabilities:", 17, 1)
        self.entries["Assets"] = create_label_entry(scrollable_frame, "Assets:", 18, 0)
        self.entries["Source of Funds"] = create_label_entry(scrollable_frame, "Source of Funds:", 18, 1)

        # Nominee Details
        ttk.Label(scrollable_frame, text="Nominee Details", font=("Arial", 16, "bold")).grid(row=19, column=0, columnspan=4, sticky="w", pady=10)
        self.entries["Nominee Full Name"] = create_label_entry(scrollable_frame, "Full Name**:", 20, 0)
        self.entries["Nominee Relationship"] = create_label_entry(scrollable_frame, "Relationship**:", 20, 1)
        self.entries["Nominee Address"] = create_label_entry(scrollable_frame, "Address**:", 21, 0)
        self.entries["Nominee Contact"] = create_label_entry(scrollable_frame, "Contact Number**:", 21, 1)
        self.entries["Nominee ID Details"] = create_label_entry(scrollable_frame, "ID Details:", 22, 0)

        # Consent and signature
        self.consent_checkbox = ttk.Checkbutton(scrollable_frame, text=" ** I consent to the terms and conditions.", variable=self.consent_var)
        self.consent_checkbox.grid(row=23, column=0, columnspan=2, pady=10, sticky="w")

        ttk.Label(scrollable_frame, text="Signature (type your full name):").grid(row=24, column=0, sticky="e", padx=5, pady=4)
        self.entries["Signature"] = ttk.Entry(scrollable_frame, width=40)
        self.entries["Signature"].grid(row=24, column=1, sticky="w", padx=5, pady=4)

        ttk.Label(scrollable_frame, text="Date (DD/MM/YYYY):").grid(row=24, column=2, sticky="e", padx=5, pady=4)
        self.entries["Date"] = ttk.Entry(scrollable_frame, width=20)
        self.entries["Date"].grid(row=24, column=3, sticky="w", padx=5, pady=4)

        # File uploads
        ttk.Label(scrollable_frame, text="Upload Documents", font=("Arial", 16, "bold")).grid(row=25, column=0, columnspan=4, sticky="w", pady=10)

        def add_file_upload(row, label_text, file_key):
            ttk.Label(scrollable_frame, text=label_text).grid(row=row, column=0, sticky="e", padx=5, pady=4)
            entry = ttk.Entry(scrollable_frame, width=40)
            entry.grid(row=row, column=1, sticky="w", padx=5, pady=4)
            def browse_file():
                filename = filedialog.askopenfilename(title=f"Select {label_text}")
                if filename:
                    entry.delete(0, tk.END)
                    entry.insert(0, filename)
                    self.files[file_key] = filename
            ttk.Button(scrollable_frame, text="Browse", command=browse_file).grid(row=row, column=2, sticky="w", padx=5, pady=4)
            return entry

        self.entries["ID Proof"] = add_file_upload(26, "ID Proof:", "ID Proof")
        self.entries["Address Proof"] = add_file_upload(27, "Address Proof:", "Address Proof")
        self.entries["Income Proof"] = add_file_upload(28, "Income Proof:", "Income Proof")

        ttk.Button(scrollable_frame, text="Submit Application", command=self.submit_application).grid(row=29, column=0, columnspan=4, pady=20)

    def create_bank_function(self, function_type):
        content_frame = ttk.Frame(self.main_container)
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)

        if function_type == "balance":
            # Balance check interface
            ttk.Label(content_frame, text="Check Account Balance", font=("Arial", 16, "bold")).pack(pady=20)
            
            self.account_name_var = tk.StringVar()
            ttk.Label(content_frame, text="Full Name:").pack(pady=5)
            ttk.Entry(content_frame, textvariable=self.account_name_var, width=30).pack(pady=5)
            
            ttk.Button(content_frame, text="Check Balance", command=self.check_balance).pack(pady=20)
            
        else:
            # Deposit/Withdraw interface
            ttk.Label(content_frame, text=f"{'Deposit' if function_type == 'deposit' else 'Withdraw'} Money", 
                     font=("Arial", 16, "bold")).pack(pady=20)

            self.account_name_var = tk.StringVar()
            self.amount_var = tk.DoubleVar()

            ttk.Label(content_frame, text="Full Name:").pack(pady=5)
            ttk.Entry(content_frame, textvariable=self.account_name_var, width=30).pack(pady=5)

            ttk.Label(content_frame, text="Amount:").pack(pady=5)
            ttk.Entry(content_frame, textvariable=self.amount_var, width=30).pack(pady=5)

            if function_type == "deposit":
                ttk.Button(content_frame, text="Deposit", command=self.deposit_amount).pack(pady=20)
            else:
                ttk.Button(content_frame, text="Withdraw", command=self.withdraw_amount).pack(pady=20)

    def check_balance(self):
        name = self.account_name_var.get().strip()
        if not name:
            messagebox.showerror("Error", "Please enter a valid name")
            return

        self.cursor.execute("SELECT initial_deposit FROM applications WHERE full_name=?", (name,))
        result = self.cursor.fetchone()
        
        if result:
            balance = float(result[0])
            messagebox.showinfo("Account Balance", f"Account Balance for {name}: ₹{balance:,.2f}")
        else:
            messagebox.showerror("Error", "Account not found")

    def submit_application(self):
        if not self.consent_var.get():
            messagebox.showerror("Consent Required", "You must consent to the terms and conditions to proceed.")
            return

        data = {}
        for key, widget in self.entries.items():
            if isinstance(widget, ttk.Entry):
                data[key] = widget.get().strip()
            elif isinstance(widget, ttk.Combobox):
                data[key] = widget.get()
            elif isinstance(widget, scrolledtext.ScrolledText):
                data[key] = widget.get("1.0", tk.END).strip()
            else:
                data[key] = ""

        # Define the correct keys based on self.entries
        required_fields = [
        "Full Name", "Date of Birth", "Gender", "Nationality", "Marital Status",
        "Residential Address", "Permanent Address", "Phone Number", "Email",
        "ID Type", "Nominee Full Name","Nominee Address","Nominee Contact",
        "Employment Status", "Account Type", "Currency Preference", "Initial Deposit",
        "Signature", "Date"
        ]

        # Check for missing fields
        missing_fields = [field for field in required_fields if not data.get(field)]
        if missing_fields:
            messagebox.showerror("Missing Required Fields",
                             "Please fill in the following fields:\n" + "\n".join(missing_fields))
            return

        try:
            self.cursor.execute('''
            INSERT INTO applications (
                full_name, dob, gender, nationality, marital_status, residential_address, permanent_address,
                phone, email, id_type, id_number, tax_id, employment_status, employer_name, employer_address,
                position, annual_income, employment_duration, account_type, currency_preference, initial_deposit,
                other_bank_accounts, current_liabilities, assets, source_of_funds, nominee_full_name,
                nominee_relationship, nominee_address, nominee_contact, nominee_id_details, consent,
                signature, date, id_proof, address_proof, income_proof, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data["Full Name"], data["Date of Birth"], data["Gender"], data["Nationality"], data["Marital Status"],
            data["Residential Address"], data["Permanent Address"], data["Phone Number"], data["Email"],
            data["ID Type"], data["ID Number"], data["Tax Identification Number"], data["Employment Status"],
            data.get("Employer Name", ""), data.get("Employer Address", ""), data.get("Position", ""), data.get("Annual Income", ""),
            data.get("Employment Duration", ""), data["Account Type"], data["Currency Preference"], data["Initial Deposit"],
            data.get("Other Bank Accounts", ""), data.get("Current Liabilities", ""), data.get("Assets", ""), data.get("Source of Funds", ""),
            data.get("Nominee Full Name", ""), data.get("Nominee Relationship", ""), data.get("Nominee Address", ""),
            data.get("Nominee Contact", ""), data.get("Nominee ID Details", ""), self.consent_var.get(),
            data["Signature"], data["Date"], self.files.get("ID Proof"), self.files.get("Address Proof"), self.files.get("Income Proof"), "Pending"
            ))
            self.conn.commit()
            messagebox.showinfo("Success", "Application submitted successfully!")
            self.clear_form()
            self.create_initial_screen()  # Return to home screen
        except Exception as e:
            messagebox.showerror("Database Error", str(e))

    def clear_form(self):
        for widget in self.entries.values():
            if isinstance(widget, ttk.Entry) or isinstance(widget, ttk.Combobox):
                widget.delete(0, tk.END) if isinstance(widget, ttk.Entry) else widget.set('')
            elif isinstance(widget, scrolledtext.ScrolledText):
                widget.delete("1.0", tk.END)
        self.consent_var.set(0)
        self.files = {"ID Proof": "", "Address Proof": "", "Income Proof": ""}

    def deposit_amount(self):
        name = self.account_name_var.get().strip()
        amount = float(self.amount_var.get())
        if not name or amount <= 0:
            messagebox.showerror("Error", "Enter valid name and amount")
            return

        self.cursor.execute("SELECT initial_deposit FROM applications WHERE full_name=?", (name,))
        result = self.cursor.fetchone()
        
        if result:
            new_balance = float(result[0]) + amount
            self.cursor.execute("UPDATE applications SET initial_deposit=? WHERE full_name=?", (new_balance, name))
            self.conn.commit()
            messagebox.showinfo("Success", f"Deposited ₹{amount:,.2f}. New Balance: ₹{new_balance:,.2f}")
        else:
            messagebox.showerror("Error", "Account not found")

    def withdraw_amount(self):
        name = self.account_name_var.get().strip()
        amount = float(self.amount_var.get())
        if not name or amount <= 0:
            messagebox.showerror("Error", "Enter valid name and amount")
            return

        self.cursor.execute("SELECT initial_deposit FROM applications WHERE full_name=?", (name,))
        result = self.cursor.fetchone()
        if result:
            current_balance = float(result[0])
            if amount > current_balance:
                messagebox.showerror("Error", "Insufficient funds")
                return
            new_balance = current_balance - amount
            self.cursor.execute("UPDATE applications SET initial_deposit=? WHERE full_name=?", (new_balance, name))
            self.conn.commit()
            messagebox.showinfo("Success", f"Withdrawn ₹{amount:,.2f}. New Balance: ₹{new_balance:,.2f}")
        else:
            messagebox.showerror("Error", "Account not found")

    def load_user_data(self):
        pass  # Placeholder for user-specific data loading


if __name__ == "__main__":
    app = LoginSystem()
    app.mainloop()