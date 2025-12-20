# gui/main_window.py
import tkinter as tk
from tkinter import ttk, messagebox
import webbrowser
from config import app_config
import os


class MainWindow(tk.Frame):
    """پنجره اصلی برنامه"""
   
    def __init__(self, parent, username, logout_callback):
        super().__init__(parent)
        self.parent = parent
        self.username = username
        self.logout_callback = logout_callback
       
        self.setup_ui()
        self.load_dashboard()
   
    def setup_ui(self):
        """ایجاد رابط کاربری اصلی"""
        # تنظیمات پنجره
        self.parent.title(f"{app_config.APP_NAME} - کاربر: {self.username}")
       
        # ایجاد منو بار
        self.create_menu_bar()
       
        # ایجاد نوار ابزار
        self.create_toolbar()
       
        # ایجاد نوار وضعیت
        self.create_status_bar()
       
        # ایجاد فریم اصلی
        self.main_container = tk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.main_container.pack(fill=tk.BOTH, expand=True)
       
        # ایجاد سایدبار
        self.create_sidebar()
       
        # ایجاد ناحیه محتوا
        self.content_frame = tk.Frame(self.main_container, bg="white")
        self.main_container.add(self.content_frame)
       
        self.pack(fill=tk.BOTH, expand=True)
   
    def create_menu_bar(self):
        """ایجاد منوی اصلی"""
        menubar = tk.Menu(self.parent)
        self.parent.config(menu=menubar)
       
        # منوی فایل
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="فایل", menu=file_menu)
        file_menu.add_command(label="پشتیبان‌گیری", command=self.backup_database)
        file_menu.add_separator()
        file_menu.add_command(label="خروج", command=self.logout)
       
        # منوی عملیات
        ops_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="عملیات", menu=ops_menu)
        ops_menu.add_command(label="ثبت خرید جدید", command=lambda: self.load_module("purchases"))
        ops_menu.add_command(label="ثبت فروش جدید", command=lambda: self.load_module("sales"))
        ops_menu.add_separator()
        ops_menu.add_command(label="پرداخت به فروشنده", command=lambda: self.load_module("supplier_payments"))
        ops_menu.add_command(label="دریافت از تاجر", command=lambda: self.load_module("merchant_payments"))
       
        # منوی گزارشات
        report_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="گزارشات", menu=report_menu)
        report_menu.add_command(label="گزارش روزانه", command=lambda: self.load_module("daily_report"))
        report_menu.add_command(label="گزارش مالی", command=lambda: self.load_module("financial_report"))
        report_menu.add_command(label="گزارش موجودی", command=lambda: self.load_module("inventory_report"))
        report_menu.add_command(label="گزارش بدهی‌ها", command=lambda: self.load_module("debt_report"))
       
        # منوی راهنما
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="راهنما", menu=help_menu)
        help_menu.add_command(label="راهنمای کاربری", command=self.show_user_guide)
        help_menu.add_command(label="درباره برنامه", command=self.show_about)
   
    def create_toolbar(self):
        """ایجاد نوار ابزار"""
        toolbar = tk.Frame(self, bd=1, relief=tk.RAISED, bg="#f0f0f0")
        toolbar.pack(side=tk.TOP, fill=tk.X)
       
        # دکمه‌های نوار ابزار
        buttons = [
            ("🏠 داشبورد", self.load_dashboard, app_config.PRIMARY_COLOR),
            ("👥 فروشندگان", lambda: self.load_module("suppliers"), app_config.SECONDARY_COLOR),
            ("🛒 تجار", lambda: self.load_module("merchants"), app_config.SUCCESS_COLOR),
            ("📦 محصولات", lambda: self.load_module("products"), app_config.INFO_COLOR),
            ("📥 خرید", lambda: self.load_module("purchases"), app_config.WARNING_COLOR),
            ("📤 فروش", lambda: self.load_module("sales"), app_config.DANGER_COLOR),
            ("📊 گزارش", lambda: self.load_module("reports"), "#6f42c1"),
            ("⚙️ تنظیمات", lambda: self.load_module("settings"), "#17a2b8"),
        ]
       
        for text, command, color in buttons:
            btn = tk.Button(
                toolbar,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=(app_config.FONT_NAME, 10),
                relief=tk.FLAT,
                padx=15,
                pady=5,
                cursor="hand2"
            )
            btn.pack(side=tk.LEFT, padx=2, pady=2)
   
    def create_sidebar(self):
        """ایجاد سایدبار"""
        sidebar = tk.Frame(self.main_container, width=200, bg="#f8f9fa", bd=1, relief=tk.RAISED)
        self.main_container.add(sidebar)
       
        # عنوان سایدبار
        title_label = tk.Label(
            sidebar,
            text="منوی اصلی",
            font=(app_config.FONT_NAME, 12, "bold"),
            bg="#343a40",
            fg="white",
            pady=10
        )
        title_label.pack(fill=tk.X)
       
        # لیست ماژول‌ها
        modules = [
            ("📊 داشبورد", self.load_dashboard),
            ("👤 مدیریت فروشندگان", lambda: self.load_module("suppliers")),
            ("👥 مدیریت تجار", lambda: self.load_module("merchants")),
            ("🏷️ انواع آلو", lambda: self.load_module("product_types")),
            ("📦 محصولات", lambda: self.load_module("products")),
            ("📥 خریدها", lambda: self.load_module("purchases")),
            ("📤 فروش‌ها", lambda: self.load_module("sales")),
            ("💰 موجودی انبار", lambda: self.load_module("inventory")),
            ("💳 پرداخت‌ها", lambda: self.load_module("payments")),
            ("🏦 سرمایه", lambda: self.load_module("capital")),
            ("💸 مصارف", lambda: self.load_module("expenses")),
            ("💰 درآمدها", lambda: self.load_module("incomes")),
            ("📈 گزارشات", lambda: self.load_module("reports")),
            ("⚙️ تنظیمات", lambda: self.load_module("settings")),
        ]
       
        for text, command in modules:
            btn = tk.Button(
                sidebar,
                text=text,
                command=command,
                font=(app_config.FONT_NAME, 10),
                bg="white",
                fg="#495057",
                anchor="w",
                relief=tk.FLAT,
                padx=20,
                pady=8,
                cursor="hand2",
                width=20
            )
            btn.pack(fill=tk.X, padx=5, pady=1)
       
        # جداکننده
        tk.Frame(sidebar, height=2, bg="#dee2e6").pack(fill=tk.X, pady=10)
       
        # اطلاعات کاربر
        user_frame = tk.Frame(sidebar, bg="#e9ecef", padx=10, pady=10)
        user_frame.pack(fill=tk.X, side=tk.BOTTOM)
       
        tk.Label(
            user_frame,
            text=f"👤 کاربر: {self.username}",
            font=(app_config.FONT_NAME, 10),
            bg="#e9ecef",
            fg="#495057"
        ).pack(anchor="w")
       
        tk.Button(
            user_frame,
            text="🚪 خروج",
            command=self.logout,
            bg=app_config.DANGER_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, 10),
            relief=tk.FLAT,
            padx=15,
            pady=5,
            cursor="hand2"
        ).pack(pady=(10, 0), fill=tk.X)
   
    def create_status_bar(self):
        """ایجاد نوار وضعیت"""
        status_bar = tk.Frame(self, bd=1, relief=tk.SUNKEN, bg="#f0f0f0")
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
       
        # وضعیت دیتابیس
        from database import db
        db_status = "✅ متصل" if db.is_connected() else "❌ قطع"
       
        tk.Label(
            status_bar,
            text=f"پایگاه داده: {db_status} | کاربر: {self.username} | {app_config.APP_NAME} v{app_config.APP_VERSION}",
            font=(app_config.FONT_NAME, 9),
            bg="#f0f0f0",
            fg="#666"
        ).pack(side=tk.LEFT, padx=10)
       
        # تاریخ و ساعت
        from datetime import datetime
        self.time_label = tk.Label(
            status_bar,
            text=datetime.now().strftime("%Y/%m/%d %H:%M:%S"),
            font=(app_config.FONT_NAME, 9),
            bg="#f0f0f0",
            fg="#666"
        )
        self.time_label.pack(side=tk.RIGHT, padx=10)
       
        # به‌روزرسانی زمان
        self.update_time()
   
    def update_time(self):
        """به‌روزرسانی زمان در نوار وضعیت"""
        from datetime import datetime
        self.time_label.config(text=datetime.now().strftime("%Y/%m/%d %H:%M:%S"))
        self.parent.after(1000, self.update_time)
   
    def load_dashboard(self):
        """بارگذاری داشبورد"""
        self.clear_content()
        from gui.dashboard import Dashboard
        dashboard = Dashboard(self.content_frame)
        dashboard.pack(fill=tk.BOTH, expand=True)
   
    def load_module(self, module_name: str):
        """بارگذاری ماژول مورد نظر"""
        self.clear_content()
       
        try:
            if module_name == "suppliers":
                from gui.suppliers import SuppliersModule
                module = SuppliersModule(self.content_frame)
               
            elif module_name == "merchants":
                from gui.modules.merchants import MerchantsModule
                module = MerchantsModule(self.content_frame)
               
            elif module_name == "products":
                from gui.modules.products import ProductsModule
                module = ProductsModule(self.content_frame)
               
            elif module_name == "purchases":
                from gui.modules.purchases import PurchasesModule
                module = PurchasesModule(self.content_frame)
               
            elif module_name == "sales":
                from gui.modules.sales import SalesModule
                module = SalesModule(self.content_frame)
               
            elif module_name == "reports":
                from gui.modules.reports import ReportsModule
                module = ReportsModule(self.content_frame)
               
            else:
                # اگر ماژول پیدا نشد، پیام نشان بده
                tk.Label(
                    self.content_frame,
                    text=f"ماژول '{module_name}' در حال توسعه است",
                    font=(app_config.FONT_NAME, 14),
                    bg="white",
                    fg="#666"
                ).pack(expand=True)
                return
           
            module.pack(fill=tk.BOTH, expand=True)
           
        except ImportError as e:
            messagebox.showerror("خطا", f"ماژول '{module_name}' یافت نشد: {str(e)}")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری ماژول: {str(e)}")
   
    def clear_content(self):
        """پاک کردن محتوای فعلی"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
   
    def backup_database(self):
        """پشتیبان‌گیری از دیتابیس"""
        try:
            from utils.backup import DatabaseBackup
            backup = DatabaseBackup()
            if backup.create_backup():
                messagebox.showinfo("موفقیت", "پشتیبان‌گیری با موفقیت انجام شد")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در پشتیبان‌گیری: {str(e)}")
   
    def logout(self):
        """خروج از سیستم"""
        if messagebox.askyesno("خروج", "آیا از خروج از سیستم اطمینان دارید؟"):
            self.logout_callback()
   
    def show_user_guide(self):
        """نمایش راهنمای کاربری"""
        # در نسخه کامل می‌توانید PDF راهنما را باز کنید
        messagebox.showinfo("راهنما", "راهنمای کاربری در حال آماده‌سازی است")
   
    def show_about(self):
        """نمایش درباره برنامه"""
        about_text = f"""
        {app_config.APP_NAME}
        نسخه: {app_config.APP_VERSION}
       
        توسعه‌دهنده: تیم فنی فروشگاه آلو
        شرکت: {app_config.COMPANY_NAME}
       
        یک سیستم کامل برای مدیریت کسب‌وکار آلو
        با قابلیت‌های:
        • مدیریت فروشندگان و تجار
        • مدیریت موجودی و انبار
        • ثبت خرید و فروش
        • گزارش‌گیری پیشرفته
        • مدیریت مالی و حسابداری
       
        © 2024 - تمامی حقوق محفوظ است
        """
       
        messagebox.showinfo("درباره برنامه", about_text)