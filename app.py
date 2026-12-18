import os
import re
from datetime import date
import tkinter as tk
from tkinter import ttk, messagebox 
import customtkinter as ctk
from PIL import Image

from db import initialize_database
from services import (
    authenticate, register_user, get_profile, update_profile, create_booking,
    customer_bookings, cancel_booking, admin_stats, all_bookings, all_customers,
    all_drivers, available_drivers, assign_driver, driver_bookings,
    update_trip_status, set_driver_availability, estimate_fare, register_admin
)

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

BG = "#F4F7F5"
CARD = "#FFFFFF"
INK = "#172C26"
MUTED = "#718079"
GREEN = "#176B50"
GREEN_DARK = "#104B39"
MINT = "#E5F2EB"
LINE = "#E3EAE5"
RED = "#B64040"
AMBER = "#A66B16"

class CitySprintApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(os.getenv("APP_NAME", "CitySprint"))
        self.geometry("1280x820")
        self.minsize(1080, 700)
        self.configure(fg_color=BG)
        self.user = None
        self.page = None
        self._hero = None
        self.show_login()

    def clear(self):
        if self.page:
            self.page.destroy()
        self.page = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.page.pack(fill="both", expand=True)

    def card(self, parent, **kwargs):
        return ctk.CTkFrame(parent, fg_color=CARD, corner_radius=18,
                            border_width=1, border_color=LINE, **kwargs)

    def label(self, parent, text, size=14, color=INK, weight="normal", **kwargs):
        return ctk.CTkLabel(parent, text=text, font=ctk.CTkFont(size=size, weight=weight),
                            text_color=color, **kwargs)

    def button(self, parent, text, command, secondary=False, width=None):
        return ctk.CTkButton(
           parent, text=text, command=command, height=42, width=(width if width is not None else 140),
            corner_radius=11, fg_color=("#EAF2ED" if secondary else GREEN),
            hover_color=("#DCEAE1" if secondary else GREEN_DARK),
            text_color=(GREEN_DARK if secondary else "white"),
            font=ctk.CTkFont(size=13, weight="bold")
        )

    def entry(self, parent, placeholder="", **kwargs):
        return ctk.CTkEntry(parent, placeholder_text=placeholder, height=42,
                            corner_radius=10, border_color=LINE, fg_color="#FBFCFB",
                            text_color=INK, **kwargs)

    def show_login(self):
        self.user = None
        self.clear()
        shell = ctk.CTkFrame(self.page, fg_color=BG, corner_radius=0)
        shell.pack(fill="both", expand=True, padx=26, pady=26)
        shell.grid_columnconfigure(0, weight=11)
        shell.grid_columnconfigure(1, weight=9)
        shell.grid_rowconfigure(0, weight=1)

        visual = ctk.CTkFrame(shell, fg_color=GREEN_DARK, corner_radius=24)
        visual.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        visual.grid_rowconfigure(1, weight=1)
        top = ctk.CTkFrame(visual, fg_color="transparent")
        top.pack(fill="x", padx=30, pady=(28, 10))
        self.label(top, "●  CITYSPRINT", 17, "white", "bold").pack(anchor="w")
        self.label(visual, "Your city.\nYour time.\nYour ride.", 35, "white", "bold",
                   justify="left").pack(anchor="w", padx=30, pady=(30, 10))
        self.label(visual, "A smoother way to move through the city.", 14, "#D3E7DB").pack(anchor="w", padx=30)
        hero_path = os.path.join(os.path.dirname(__file__), "assets", "citysprint_hero.png")
        if os.path.exists(hero_path):
            try:
                img = Image.open(hero_path)
                img.thumbnail((760, 430))
                self._hero = ctk.CTkImage(light_image=img, dark_image=img, size=(img.width, img.height))
                ctk.CTkLabel(visual, image=self._hero, text="").pack(side="bottom", fill="x", padx=18, pady=20)
            except Exception:
                pass

        panel = self.card(shell)
        panel.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        panel.grid_columnconfigure(0, weight=1)
        self.label(panel, "Welcome back", 29, INK, "bold").pack(anchor="w", padx=36, pady=(72, 5))
        self.label(panel, "Sign in to continue your journey.", 13, MUTED).pack(anchor="w", padx=36, pady=(0, 28))
        form = ctk.CTkFrame(panel, fg_color="transparent")
        form.pack(fill="x", padx=36)
        self.label(form, "ACCOUNT TYPE", 11, MUTED, "bold").pack(anchor="w", pady=(0, 7))
        self.login_role = ctk.CTkOptionMenu(form, values=["customer", "driver", "admin"],
            height=42, fg_color="#EFF4F0", button_color=GREEN, button_hover_color=GREEN_DARK,
            text_color=INK, dropdown_text_color=INK)
        self.login_role.pack(fill="x", pady=(0, 17))
        self.label(form, "EMAIL OR USERNAME", 11, MUTED, "bold").pack(anchor="w", pady=(0, 7))
        self.login_identity = self.entry(form, "Enter your email or username")
        self.login_identity.pack(fill="x", pady=(0, 15))
        self.label(form, "PASSWORD", 11, MUTED, "bold").pack(anchor="w", pady=(0, 7))
        self.login_password = self.entry(form, "Enter your password", show="•")
        self.login_password.pack(fill="x", pady=(0, 10))
        self.show_pw = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(form, text="Show password", variable=self.show_pw,
            command=lambda: self.login_password.configure(show="" if self.show_pw.get() else "•"),
            checkbox_width=17, checkbox_height=17, text_color=MUTED).pack(anchor="w", pady=(0, 22))
        self.button(form, "Sign in  →", self.do_login).pack(fill="x")
        self.label(panel, "New to CitySprint?", 12, MUTED).pack(pady=(30, 8))
        row = ctk.CTkFrame(panel, fg_color="transparent")
        row.pack()
        self.button(row, "Create customer account", lambda: self.show_register("customer"), secondary=True).pack(side="left", padx=5)
        self.button(row, "Driver registration", lambda: self.show_register("driver"), secondary=True).pack(side="left", padx=5)
        self.login_password.bind("<Return>", lambda _e: self.do_login())
        self.login_identity.focus_set()

    def do_login(self):
        identity = self.login_identity.get().strip()
        password = self.login_password.get()
        role = self.login_role.get()
        if not identity or not password:
            messagebox.showwarning("Missing details", "Enter your username/email and password.")
            return
        try:
            user = authenticate(identity, password, role)
        except Exception as exc:
            messagebox.showerror("Database error", str(exc))
            return
        if not user:
            messagebox.showerror("Sign in failed", "The account details are incorrect or the account is inactive.")
            return
        self.user = user
        self.show_dashboard()

    def show_register(self, role):
        self.clear()
        outer = ctk.CTkFrame(self.page, fg_color=BG)
        outer.pack(fill="both", expand=True, padx=40, pady=28)
        header = ctk.CTkFrame(outer, fg_color="transparent")
        header.pack(fill="x", pady=(0, 15))
        self.button(header, "← Back to login", self.show_login, secondary=True, width=150).pack(side="left")
        self.label(header, f"{role.title()} registration", 26, INK, "bold").pack(side="left", padx=22)
        self.label(outer, "Create your CitySprint account. Fields marked * are required.", 13, MUTED).pack(anchor="w", pady=(0, 18))
        card = self.card(outer)
        card.pack(fill="both", expand=True)
        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=30, pady=24)
        form.grid_columnconfigure((0, 1), weight=1)
        self.reg_vars = {}
        fields = [
            ("full_name", "Full name *"), ("email", "Email address *"),
            ("username", "Username *"), ("phone", "Phone number *"),
            ("gender", "Gender *"), ("address", "Address *"),
            ("password", "Password (8+ characters) *"), ("confirm", "Confirm password *")
        ]
        if role == "driver":
            fields += [("license_number", "Driving license number *"),
                       ("vehicle_number", "Vehicle registration number *"),
                       ("vehicle_model", "Vehicle model *")]
        for idx, (key, title) in enumerate(fields):
            r, c = divmod(idx, 2)
            cell = ctk.CTkFrame(form, fg_color="transparent")
            cell.grid(row=r, column=c, sticky="ew", padx=10, pady=9)
            self.label(cell, title.upper(), 10, MUTED, "bold").pack(anchor="w", pady=(0, 6))
            if key == "gender":
                widget = ctk.CTkOptionMenu(cell, values=["Male", "Female", "Other", "Prefer not to say"],
                    height=42, fg_color="#EFF4F0", button_color=GREEN, text_color=INK)
            elif key in ("password", "confirm"):
                widget = self.entry(cell, title, show="•")
            else:
                widget = self.entry(cell, title)
            widget.pack(fill="x")
            self.reg_vars[key] = widget
        actions = ctk.CTkFrame(form, fg_color="transparent")
        actions.grid(row=(len(fields)+1)//2, column=0, columnspan=2, sticky="ew", padx=10, pady=(14, 0))
        self.button(actions, "Create account", lambda: self.submit_register(role)).pack(side="left")
        self.label(actions, "Admin accounts are created by the system owner using setup_admin.py.", 11, MUTED).pack(side="left", padx=18)

    def submit_register(self, role):
        data = {k: w.get().strip() for k, w in self.reg_vars.items()}
        if data["password"] != data["confirm"]:
            messagebox.showerror("Password mismatch", "The passwords do not match.")
            return
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", data["email"]):
            messagebox.showerror("Invalid email", "Enter a valid email address.")
            return
        if len(re.sub(r"\D", "", data["phone"])) < 7:
            messagebox.showerror("Invalid phone", "Enter a valid phone number.")
            return
        data.pop("confirm", None)
        try:
            if role == "admin":
                if not self.user or self.user.get("role") != "admin":
                    raise ValueError("Only an administrator can create another admin account.")
                register_admin(data, self.user["id"])
            else:
                register_user(role, data)
            messagebox.showinfo("Account created", f"Your {role} account was created.")
            if self.user and self.user.get("role") == "admin":
                self.show_dashboard()
            else:
                self.show_login()
        except Exception as exc:
            messagebox.showerror("Registration failed", str(exc))

    def show_dashboard(self):
        self.clear()
        self.page.grid_columnconfigure(1, weight=1)
        self.page.grid_rowconfigure(0, weight=1)
        sidebar = ctk.CTkFrame(self.page, fg_color=GREEN_DARK, corner_radius=0, width=236)
        sidebar.grid(row=0, column=0, sticky="nsw")
        sidebar.grid_propagate(False)
        self.label(sidebar, "●  CITYSPRINT", 18, "white", "bold").pack(anchor="w", padx=24, pady=(28, 3))
        self.label(sidebar, "MOVE WITH CONFIDENCE", 9, "#A9C9B6", "bold").pack(anchor="w", padx=26, pady=(0, 28))
        self.label(sidebar, self.user["full_name"], 14, "white", "bold").pack(anchor="w", padx=24)
        self.label(sidebar, self.user["role"].upper(), 10, "#B9D4C4", "bold").pack(anchor="w", padx=24, pady=(3, 22))
        role = self.user["role"]
        nav = {
            "customer": [("Overview", self.customer_home), ("Book a ride", self.customer_book), ("My bookings", self.customer_history), ("My profile", self.profile_page)],
            "driver": [("Overview", self.driver_home), ("Assigned trips", self.driver_trips), ("My profile", self.profile_page)],
            "admin": [("Overview", self.admin_home), ("All bookings", self.admin_bookings), ("Assign trips", self.admin_assign), ("Customers", self.admin_customers), ("Drivers", self.admin_drivers), ("Register driver", lambda: self.show_register("driver")), ("Register admin", lambda: self.show_register("admin"))]
        }[role]
        for title, command in nav:
            ctk.CTkButton(sidebar, text=title, command=command, anchor="w", height=42,
                corner_radius=10, fg_color="transparent", hover_color="#24664F",
                text_color="white", font=ctk.CTkFont(size=13)).pack(fill="x", padx=14, pady=3)
        ctk.CTkFrame(sidebar, fg_color="transparent").pack(fill="both", expand=True)
        self.button(sidebar, "Log out", self.logout, secondary=True).pack(fill="x", padx=16, pady=22)
        self.content = ctk.CTkFrame(self.page, fg_color=BG, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_columnconfigure(0, weight=1)
        self.customer_home() if role == "customer" else self.driver_home() if role == "driver" else self.admin_home()

    def logout(self):
        self.user = None
        self.show_login()

    def page_header(self, title, subtitle):
        for child in self.content.winfo_children():
            child.destroy()
        head = ctk.CTkFrame(self.content, fg_color="transparent")
        head.pack(fill="x", padx=30, pady=(26, 18))
        self.label(head, title, 27, INK, "bold").pack(anchor="w")
        self.label(head, subtitle, 12, MUTED).pack(anchor="w", pady=(4, 0))
        return head

    def stat_card(self, parent, title, value, note=""):
        card = self.card(parent)
        self.label(card, title.upper(), 10, MUTED, "bold").pack(anchor="w", padx=18, pady=(17, 5))
        self.label(card, str(value), 28, GREEN_DARK, "bold").pack(anchor="w", padx=18)
        if note:
            self.label(card, note, 10, MUTED).pack(anchor="w", padx=18, pady=(3, 15))
        else:
            ctk.CTkFrame(card, fg_color="transparent", height=15).pack()
        return card

    def table(self, parent, columns, rows, height=13):
        wrap = self.card(parent)
        wrap.pack(fill="both", expand=True, padx=30, pady=(0, 24))
        frame = ctk.CTkFrame(wrap, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=12, pady=12)
        tree = ttk.Treeview(frame, columns=tuple(columns.keys()), show="headings", height=height)
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="white", foreground=INK, fieldbackground="white",
                        rowheight=31, borderwidth=0, font=("Segoe UI", 9))
        style.configure("Treeview.Heading", background="#EAF2ED", foreground=GREEN_DARK,
                        font=("Segoe UI", 9, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", "#D7EBDD")], foreground=[("selected", INK)])
        for col, title in columns.items():
            tree.heading(col, text=title)
            tree.column(col, width=130, minwidth=80, anchor="w")
        for row in rows:
            vals = [row.get(c, "") for c in columns]
            tree.insert("", "end", iid=str(row.get("id", "")) or None, values=vals)
        yscroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        xscroll = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)
        tree.grid(row=0, column=0, sticky="nsew")
        yscroll.grid(row=0, column=1, sticky="ns")
        xscroll.grid(row=1, column=0, sticky="ew")
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)
        return tree

    def customer_home(self):
        self.page_header("Good day, " + self.user["full_name"].split()[0], "Your next ride is just a few details away.")
        actions = ctk.CTkFrame(self.content, fg_color="transparent")
        actions.pack(fill="x", padx=30, pady=(0, 16))
        self.button(actions, "＋  Book a ride", self.customer_book, width=160).pack(side="left")
        self.button(actions, "View my bookings", self.customer_history, secondary=True, width=160).pack(side="left", padx=10)
        try:
            rows = customer_bookings(self.user["id"])
            active = sum(1 for r in rows if r["status"] not in ("Completed", "Cancelled"))
            completed = sum(1 for r in rows if r["status"] == "Completed")
            stats = ctk.CTkFrame(self.content, fg_color="transparent")
            stats.pack(fill="x", padx=30, pady=5)
            for i, (title, val, note) in enumerate([("Total rides", len(rows), "All your bookings"),
                ("Active rides", active, "Awaiting or underway"), ("Completed", completed, "Successfully completed")]):
                self.stat_card(stats, title, val, note).grid(row=0, column=i, sticky="ew", padx=(0, 12))
                stats.grid_columnconfigure(i, weight=1)
            self.label(self.content, "RECENT BOOKINGS", 11, MUTED, "bold").pack(anchor="w", padx=32, pady=(22, 10))
            recent = rows[:5]
            self.table(self.content, {"booking_code":"Booking ID","pickup_address":"Pickup",
                "dropoff_address":"Destination","pickup_date":"Date","status":"Status"}, recent, height=6)
        except Exception as exc:
            self.error_panel(exc)

    def customer_book(self):
        self.page_header("Book your ride", "Choose your journey details. Your estimated fare is shown before booking.")
        card = self.card(self.content)
        card.pack(fill="x", padx=30, pady=(0, 24))
        form = ctk.CTkFrame(card, fg_color="transparent")
        form.pack(fill="x", padx=24, pady=22)
        form.grid_columnconfigure((0,1), weight=1)
        fields = {}
        def add(key, title, r, c, options=None, placeholder=""):
            box = ctk.CTkFrame(form, fg_color="transparent")
            box.grid(row=r, column=c, sticky="ew", padx=9, pady=8)
            self.label(box, title.upper(), 10, MUTED, "bold").pack(anchor="w", pady=(0,6))
            w = (ctk.CTkOptionMenu(box, values=options, height=42, fg_color="#EFF4F0",
                 button_color=GREEN, text_color=INK) if options else self.entry(box, placeholder))
            w.pack(fill="x")
            fields[key] = w
        add("pickup_address","Pickup location",0,0,placeholder="e.g. Thamel, Kathmandu")
        add("dropoff_address","Destination",0,1,placeholder="e.g. Tribhuvan International Airport")
        add("pickup_date","Pickup date (YYYY-MM-DD)",1,0,placeholder=date.today().isoformat())
        add("pickup_time","Pickup time (HH:MM)",1,1,placeholder="09:30")
        add("vehicle_type","Vehicle type",2,0,["Mini","Sedan","SUV","Premium"])
        add("passengers","Passengers",2,1,["1","2","3","4","5","6","7"])
        add("payment_method","Payment method",3,0,["Cash","Online"])
        add("notes","Additional notes",3,1,placeholder="Optional instructions")
        fare_label = self.label(form, "Estimated base fare: NPR 500", 16, GREEN_DARK, "bold")
        fare_label.grid(row=4, column=0, sticky="w", padx=9, pady=12)
        def refresh_fare(_=None):
            fare_label.configure(text=f"Estimated base fare: NPR {estimate_fare(fields['vehicle_type'].get()):,.0f}")
        fields["vehicle_type"].configure(command=refresh_fare)
        self.button(form, "Confirm booking", lambda: self.submit_booking(fields), width=180).grid(row=4,column=1,sticky="e",padx=9,pady=12)
        self.label(self.content, "Fare is an indicative base estimate, not a distance-based quote.", 11, MUTED).pack(anchor="w", padx=32)

    def submit_booking(self, fields):
        data = {k: v.get().strip() for k,v in fields.items()}
        data["passengers"] = data["passengers"] or "1"
        data["pickup_date"] = data["pickup_date"] or date.today().isoformat()
        data["pickup_time"] = data["pickup_time"] or "09:00"
        try:
            from datetime import datetime
            datetime.strptime(data["pickup_date"], "%Y-%m-%d")
            datetime.strptime(data["pickup_time"], "%H:%M")
            if int(data["passengers"]) < 1 or int(data["passengers"]) > 7:
                raise ValueError("Passenger count must be between 1 and 7.")
            code, fare = create_booking(self.user["id"], data)
            messagebox.showinfo("Ride requested", f"Booking {code} created.\nEstimated base fare: NPR {fare:,.0f}\nAn administrator will assign a driver.")
            self.customer_history()
        except Exception as exc:
            messagebox.showerror("Booking failed", str(exc))

    def customer_history(self):
        self.page_header("My bookings", "Review your ride requests, driver assignments and trip progress.")
        try:
            rows = customer_bookings(self.user["id"])
            tree = self.table(self.content, {"booking_code":"Booking ID","pickup_address":"Pickup",
                "dropoff_address":"Destination","pickup_date":"Date","pickup_time":"Time",
                "vehicle_type":"Vehicle","estimated_fare":"Fare (NPR)","driver_name":"Driver","status":"Status"}, rows, 15)
            action = ctk.CTkFrame(self.content, fg_color="transparent")
            action.pack(fill="x", padx=30, pady=(0,20))
            def cancel():
                sel = tree.selection()
                if not sel:
                    messagebox.showwarning("Select booking", "Select a booking first.")
                    return
                try:
                    cancel_booking(self.user["id"], int(sel[0]))
                    messagebox.showinfo("Cancelled", "Your booking was cancelled.")
                    self.customer_history()
                except Exception as exc:
                    messagebox.showerror("Cannot cancel", str(exc))
            self.button(action, "Cancel selected request", cancel, secondary=True, width=200).pack(side="left")
        except Exception as exc:
            self.error_panel(exc)

    def driver_home(self):
        self.page_header("Driver overview", "Your assigned journeys and availability.")
        try:
            rows = driver_bookings(self.user["id"])
            active = sum(1 for r in rows if r["status"] in ("Assigned","Accepted","In Progress"))
            profile = get_profile(self.user["id"])
            stats = ctk.CTkFrame(self.content, fg_color="transparent")
            stats.pack(fill="x", padx=30)
            for i,(t,v,n) in enumerate([("Assigned trips",len(rows),"All trip records"),
                ("Active trips",active,"Current workload"),("Availability",profile.get("availability","—"),"Driver status")]):
                self.stat_card(stats,t,v,n).grid(row=0,column=i,sticky="ew",padx=(0,12))
                stats.grid_columnconfigure(i,weight=1)
            self.label(self.content, "LATEST ASSIGNMENTS", 11, MUTED, "bold").pack(anchor="w",padx=32,pady=(24,10))
            self.table(self.content, {"booking_code":"Booking ID","customer_name":"Customer",
                "pickup_address":"Pickup","dropoff_address":"Destination","pickup_date":"Date","status":"Status"}, rows[:6], 7)
            tools = ctk.CTkFrame(self.content, fg_color="transparent")
            tools.pack(fill="x", padx=30, pady=(0,20))
            self.button(tools,"View assigned trips",self.driver_trips,width=170).pack(side="left")
            self.button(tools,"Edit profile",self.profile_page,secondary=True,width=140).pack(side="left",padx=10)
        except Exception as exc:
            self.error_panel(exc)

    def driver_trips(self):
        self.page_header("Assigned trips", "Accept, start and complete your assigned rides in sequence.")
        try:
            rows = driver_bookings(self.user["id"])
            tree = self.table(self.content, {"booking_code":"Booking ID","customer_name":"Customer",
                "customer_phone":"Customer phone","pickup_address":"Pickup","dropoff_address":"Destination",
                "pickup_date":"Date","pickup_time":"Time","status":"Status"}, rows, 14)
            bar = ctk.CTkFrame(self.content, fg_color="transparent")
            bar.pack(fill="x", padx=30, pady=(0,22))
            def update(status):
                sel = tree.selection()
                if not sel:
                    messagebox.showwarning("Select trip","Select a trip first.")
                    return
                try:
                    update_trip_status(int(sel[0]),self.user["id"],status)
                    messagebox.showinfo("Trip updated",f"Trip status changed to {status}.")
                    self.driver_trips()
                except Exception as exc:
                    messagebox.showerror("Update failed",str(exc))
            for title,status in [("Accept trip","Accepted"),("Start trip","In Progress"),("Complete trip","Completed")]:
                self.button(bar,title,lambda s=status:update(s),secondary=(status!="Accepted"),width=145).pack(side="left",padx=(0,8))
            profile = get_profile(self.user["id"])
            self.label(bar, f"Current availability: {profile.get('availability','—')}", 12, MUTED).pack(side="right")
        except Exception as exc:
            self.error_panel(exc)

    def profile_page(self):
        self.page_header("My profile", "Keep your contact and account information up to date.")
        try:
            p = get_profile(self.user["id"])
            card = self.card(self.content)
            card.pack(fill="x", padx=30, pady=(0,25))
            form = ctk.CTkFrame(card, fg_color="transparent")
            form.pack(fill="x", padx=24, pady=22)
            form.grid_columnconfigure((0,1),weight=1)
            vars_ = {}
            keys = [("full_name","Full name"),("email","Email"),("phone","Phone"),("gender","Gender"),("address","Address")]
            if self.user["role"] == "driver":
                keys += [("license_number","Driving license"),("vehicle_number","Vehicle number"),("vehicle_model","Vehicle model")]
            for idx,(key,title) in enumerate(keys):
                r,c=divmod(idx,2)
                box=ctk.CTkFrame(form,fg_color="transparent")
                box.grid(row=r,column=c,sticky="ew",padx=9,pady=8)
                self.label(box,title.upper(),10,MUTED,"bold").pack(anchor="w",pady=(0,6))
                if key=="gender":
                    w=ctk.CTkOptionMenu(box,values=["Male","Female","Other","Prefer not to say"],
                        height=42,fg_color="#EFF4F0",button_color=GREEN,text_color=INK)
                    w.set(p.get(key,"Prefer not to say"))
                else:
                    w=self.entry(box,str(p.get(key,"") or ""))
                w.pack(fill="x")
                vars_[key]=w
            def save():
                data={k:w.get().strip() for k,w in vars_.items()}
                data["role"]=self.user["role"]
                if not data["full_name"] or not data["email"] or not data["phone"] or not data["address"]:
                    messagebox.showwarning("Missing fields","Complete all profile fields.")
                    return
                try:
                    update_profile(self.user["id"],data)
                    self.user["full_name"]=data["full_name"]
                    self.user["email"]=data["email"]
                    messagebox.showinfo("Saved","Profile updated successfully.")
                    self.profile_page()
                except Exception as exc:
                    messagebox.showerror("Update failed",str(exc))
            self.button(form,"Save changes",save,width=160).grid(row=(len(keys)+1)//2,column=0,sticky="w",padx=9,pady=14)
            if self.user["role"]=="driver":
                availability = p.get("availability","Available")
                self.label(form,f"DRIVER AVAILABILITY: {availability.upper()}",11,GREEN_DARK,"bold").grid(row=(len(keys)+1)//2,column=1,sticky="e",padx=9)
                def toggle():
                    try:
                        new="Offline" if get_profile(self.user["id"]).get("availability")=="Available" else "Available"
                        set_driver_availability(self.user["id"],new)
                        self.profile_page()
                    except Exception as exc:
                        messagebox.showerror("Availability update",str(exc))
                if availability != "Busy":
                    self.button(form,"Toggle availability",toggle,secondary=True,width=170).grid(row=(len(keys)+2)//2,column=1,sticky="e",padx=9,pady=14)
                else:
                    self.label(form,"Availability is locked during an active trip.",10,MUTED).grid(row=(len(keys)+2)//2,column=1,sticky="e",padx=9,pady=14)
        except Exception as exc:
            self.error_panel(exc)

    def admin_home(self):
        self.page_header("Operations overview", "A live view of CitySprint bookings, customers and driver capacity.")
        try:
            s=admin_stats()
            stats=ctk.CTkFrame(self.content,fg_color="transparent")
            stats.pack(fill="x",padx=30,pady=4)
            for i,(t,v,n) in enumerate([("Customers",s.get("customers",0),"Registered accounts"),
                ("Drivers",s.get("drivers",0),"Driver profiles"),("All bookings",s.get("bookings",0),"Total requests"),
                ("Active trips",s.get("active",0),"Open ride workflow")]):
                self.stat_card(stats,t,v,n).grid(row=0,column=i,sticky="ew",padx=(0,10))
                stats.grid_columnconfigure(i,weight=1)
            self.label(self.content,"LATEST BOOKINGS",11,MUTED,"bold").pack(anchor="w",padx=32,pady=(24,10))
            rows=all_bookings()
            self.table(self.content,{"booking_code":"Booking ID","customer_name":"Customer",
                "pickup_address":"Pickup","dropoff_address":"Destination","pickup_date":"Date",
                "driver_name":"Driver","status":"Status"},rows[:8],8)
            bar=ctk.CTkFrame(self.content,fg_color="transparent")
            bar.pack(fill="x",padx=30,pady=(0,20))
            self.button(bar,"Manage bookings",self.admin_bookings,width=160).pack(side="left")
            self.button(bar,"Assign a driver",self.admin_assign,secondary=True,width=160).pack(side="left",padx=10)
        except Exception as exc:
            self.error_panel(exc)

    def admin_bookings(self):
        self.page_header("All bookings", "Review every booking, its customer, assigned driver and current status.")
        try:
            rows=all_bookings()
            self.table(self.content,{"booking_code":"Booking ID","customer_name":"Customer",
                "customer_phone":"Phone","pickup_address":"Pickup","dropoff_address":"Destination",
                "pickup_date":"Date","pickup_time":"Time","vehicle_type":"Vehicle",
                "estimated_fare":"Fare","driver_name":"Driver","status":"Status"},rows,15)
        except Exception as exc:
            self.error_panel(exc)

    def admin_assign(self):
        self.page_header("Assign trips", "Select a requested booking and an available driver.")
        try:
            rows=[r for r in all_bookings() if r["status"] in ("Requested","Assigned")]
            tree=self.table(self.content,{"booking_code":"Booking ID","customer_name":"Customer",
                "pickup_address":"Pickup","dropoff_address":"Destination","pickup_date":"Date",
                "driver_name":"Current driver","status":"Status"},rows,12)
            drivers=available_drivers()
            card=self.card(self.content)
            card.pack(fill="x",padx=30,pady=(0,22))
            inner=ctk.CTkFrame(card,fg_color="transparent")
            inner.pack(fill="x",padx=20,pady=18)
            self.label(inner,"AVAILABLE DRIVER",10,MUTED,"bold").pack(anchor="w",pady=(0,7))
            choices=[f'{d["full_name"]} · {d["vehicle_model"]} · ID {d["id"]}' for d in drivers]
            if not choices:
                choices=["No available drivers"]
            select=ctk.CTkOptionMenu(inner,values=choices,height=42,fg_color="#EFF4F0",
                button_color=GREEN,text_color=INK,width=420)
            select.pack(side="left",padx=(0,12))
            def assign():
                sel=tree.selection()
                if not sel:
                    messagebox.showwarning("Select booking","Select a booking from the table.")
                    return
                if not drivers:
                    messagebox.showwarning("No drivers","There are no available drivers right now.")
                    return
                try:
                    driver_id=int(select.get().rsplit("ID ",1)[1])
                    assign_driver(int(sel[0]),driver_id,self.user["id"])
                    messagebox.showinfo("Assigned","Driver assigned successfully.")
                    self.admin_assign()
                except Exception as exc:
                    messagebox.showerror("Assignment failed",str(exc))
            self.button(inner,"Assign selected booking",assign,width=210).pack(side="left")
        except Exception as exc:
            self.error_panel(exc)

    def admin_customers(self):
        self.page_header("Customers", "View registered customer accounts and account access.")
        try:
            rows=all_customers()
            tree=self.table(self.content,{"full_name":"Name","email":"Email","phone":"Phone",
                "gender":"Gender","address":"Address","is_active":"Active"},rows,14)
            bar=ctk.CTkFrame(self.content,fg_color="transparent")
            bar.pack(fill="x",padx=30,pady=(0,22))
            def toggle():
                sel=tree.selection()
                if not sel:
                    messagebox.showwarning("Select customer","Select a customer.")
                    return
                row=next((r for r in rows if str(r["id"])==sel[0]),None)
                if not row: return
                try:
                    from services import admin_set_active
                    admin_set_active(row["id"],not bool(row["is_active"]))
                    self.admin_customers()
                except Exception as exc:
                    messagebox.showerror("Update failed",str(exc))
            self.button(bar,"Activate / deactivate selected",toggle,secondary=True,width=230).pack(side="left")
        except Exception as exc:
            self.error_panel(exc)

    def admin_drivers(self):
        self.page_header("Drivers", "View driver identity, vehicle information and availability.")
        try:
            rows=all_drivers()
            tree=self.table(self.content,{"full_name":"Name","email":"Email","phone":"Phone",
                "license_number":"License","vehicle_number":"Vehicle number","vehicle_model":"Vehicle",
                "availability":"Availability","is_active":"Active"},rows,14)
            bar=ctk.CTkFrame(self.content,fg_color="transparent")
            bar.pack(fill="x",padx=30,pady=(0,22))
            def toggle():
                sel=tree.selection()
                if not sel:
                    messagebox.showwarning("Select driver","Select a driver.")
                    return
                row=next((r for r in rows if str(r["id"])==sel[0]),None)
                if not row:return
                try:
                    from services import admin_set_active
                    admin_set_active(row["id"],not bool(row["is_active"]))
                    self.admin_drivers()
                except Exception as exc:
                    messagebox.showerror("Update failed",str(exc))
            self.button(bar,"Activate / deactivate selected",toggle,secondary=True,width=230).pack(side="left")
            self.button(bar,"Register new driver",lambda:self.show_register("driver"),width=180).pack(side="left",padx=10)
        except Exception as exc:
            self.error_panel(exc)

    def error_panel(self, exc):
        box=self.card(self.content)
        box.pack(fill="x",padx=30,pady=20)
        self.label(box,"Something needs attention",17,RED,"bold").pack(anchor="w",padx=20,pady=(18,5))
        self.label(box,str(exc),12,MUTED,wraplength=850,justify="left").pack(anchor="w",padx=20,pady=(0,18))

def main():
    try:
        initialize_database()
    except Exception as exc:
        root=ctk.CTk()
        root.withdraw()
        messagebox.showerror(
            "CitySprint database connection",
            "Could not connect to MySQL or initialize the database.\n\n"
            f"Details: {exc}\n\n"
            "Check that MySQL Server is running and your .env settings are correct."
        )
        root.destroy()
        return
    app=CitySprintApp()
    app.mainloop()

if __name__=="__main__":
    main()
