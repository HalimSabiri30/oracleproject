# gui/login_window.py
import tkinter as tk
from tkinter import ttk, messagebox
from database import db
import hashlib
from config import app_config


class LoginWindow(tk.Frame):
    """پنجره ورود به سیستم"""
   
    def __init__(self, parent, on_login_success):
        super().__init__(parent)
        self.parent = parent
        self.on_login_success = on_login_success
       
        self.setup_ui()
   
    def setup_ui(self):
        """ایجاد رابط کاربری"""
        # فریم اصلی
        main_frame = tk.Frame(self, bg=app_config.PRIMARY_COLOR)
        main_frame.pack(fill=tk.BOTH, expand=True)
       
        # فریم مرکزی
        center_frame = tk.Frame(main_frame, bg="white", bd=2, relief=tk.RAISED)
        center_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER, width=400, height=350)
       
        # عنوان
        title_label = tk.Label(
            center_frame,
            text="سیستم مدیریت آلو",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(30, 20))
       
        # زیرعنوان
        subtitle_label = tk.Label(
            center_frame,
            text="ورود به سیستم",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_LARGE),
            bg="white",
            fg="#666"
        )
        subtitle_label.pack(pady=(0, 30))
       
        # فریم فیلدهای ورودی
        input_frame = tk.Frame(center_frame, bg="white")
        input_frame.pack(pady=10, padx=40, fill=tk.X)
       
        # نام کاربری
        tk.Label(
            input_frame,
            text="نام کاربری:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).pack(fill=tk.X, pady=(0, 5))
       
        self.username_entry = ttk.Entry(input_frame, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        self.username_entry.pack(fill=tk.X, pady=(0, 15))
        self.username_entry.focus()
       
        # رمز عبور
        tk.Label(
            input_frame,
            text="رمز عبور:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).pack(fill=tk.X, pady=(0, 5))
       
        self.password_entry = ttk.Entry(
            input_frame,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            show="•"
        )
        self.password_entry.pack(fill=tk.X, pady=(0, 30))
       
        # دکمه ورود
        login_button = tk.Button(
            input_frame,
            text="ورود به سیستم",
            command=self.login,
            bg=app_config.PRIMARY_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            cursor="hand2",
            relief=tk.FLAT,
            padx=30,
            pady=10
        )
        login_button.pack(pady=(0, 10))
       
        # دکمه خروج
        exit_button = tk.Button(
            input_frame,
            text="خروج",
            command=self.parent.quit,
            bg=app_config.DANGER_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            cursor="hand2",
            relief=tk.FLAT,
            padx=30,
            pady=8
        )
        exit_button.pack()
       
        # کلید Enter برای لاگین
        self.parent.bind('<Return>', lambda event: self.login())
       
        # اطلاعات پیش‌فرض برای تست
        self.username_entry.insert(0, "admin")
        self.password_entry.insert(0, "admin123")
   
    def login(self):
        """ورود به سیستم"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
       
        if not username or not password:
            messagebox.showwarning("هشدار", "لطفاً نام کاربری و رمز عبور را وارد کنید")
            return
       
        try:
            # هش کردن رمز عبور (در سیستم واقعی باید از دیتابیس چک شود)
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
           
            # در این نسخه ساده، برای تست از کاربری ثابت استفاده می‌کنیم
            if username == "admin" and password == "admin123":
                messagebox.showinfo("موفقیت", "ورود با موفقیت انجام شد")
                self.on_login_success(username)
            else:
                # چک کردن از دیتابیس (اگر جدول کاربران داشتیم)
                self.check_database_login(username, password)
               
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ورود به سیستم: {str(e)}")
   
    def check_database_login(self, username: str, password: str):
        """چک کردن اعتبارسنجی از دیتابیس"""
        try:
            # کوئری برای چک کردن کاربر (فرضی)
            query = """
            SELECT COUNT(*) FROM users
            WHERE username = :username AND password = :password
            """
           
            # هش کردن رمز عبور
            hashed_password = hashlib.sha256(password.encode()).hexdigest()
           
            result = db.execute_query(query, (username, hashed_password))
           
            if result[0][0] > 0:
                messagebox.showinfo("موفقیت", "ورود با موفقیت انجام شد")
                self.on_login_success(username)
            else:
                messagebox.showerror("خطا", "نام کاربری یا رمز عبور اشتباه است")
               
        except Exception as e:
            # اگر جدول users وجود نداشت، برای تست اجازه ورود بده
            messagebox.showwarning("تست", "سیستم در حالت تست است. ورود موفقیت‌آمیز!")
            self.on_login_success(username)