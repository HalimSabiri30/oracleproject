# main.py
import tkinter as tk
from tkinter import messagebox
import sys
import os

# اضافه کردن مسیر ماژول‌ها
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui.login_window import LoginWindow
from database import db
from config import app_config


class AlooManagementSystem:
    """کلاس اصلی برنامه مدیریت آلو"""
   
    def __init__(self):
        self.root = tk.Tk()
        self.setup_root()
        self.current_user = None
       
    def setup_root(self):
        """تنظیمات پنجره اصلی"""
        self.root.title(app_config.APP_NAME)
        self.root.geometry(f"{app_config.WINDOW_WIDTH}x{app_config.WINDOW_HEIGHT}")
        self.root.minsize(app_config.MIN_WIDTH, app_config.MIN_HEIGHT)
       
        # مرکز کردن پنجره
        self.center_window()
       
        # تنظیم آیکون
        try:
            icon_path = os.path.join("icons", "aloo.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except:
            pass
       
        # تنظیم handler برای بستن پنجره
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
   
    def center_window(self):
        """مرکز کردن پنجره در صفحه"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
   
    def show_login(self):
        """نمایش پنجره لاگین"""
        # پاک کردن ویجت‌های قبلی
        for widget in self.root.winfo_children():
            widget.destroy()
       
        # ایجاد پنجره لاگین
        login_window = LoginWindow(self.root, self.on_login_success)
        login_window.pack(fill=tk.BOTH, expand=True)
   
    def on_login_success(self, username: str):
        """هنگام موفقیت‌آمیز بودن لاگین"""
        self.current_user = username
        self.show_main_window()
   
    def show_main_window(self):
        """نمایش پنجره اصلی"""
        # پاک کردن ویجت‌های قبلی
        for widget in self.root.winfo_children():
            widget.destroy()
       
        # ایجاد پنجره اصلی
        from gui.main_window import MainWindow
        main_window = MainWindow(self.root, self.current_user, self.logout)
        main_window.pack(fill=tk.BOTH, expand=True)
   
    def logout(self):
        """خروج از سیستم"""
        self.current_user = None
        self.show_login()
   
    def on_closing(self):
        """هنگام بسته شدن برنامه"""
        if messagebox.askokcancel("خروج", "آیا از خروج از برنامه اطمینان دارید؟"):
            # ذخیره تنظیمات و قطع اتصال
            db.disconnect()
            self.root.destroy()
   
    def run(self):
        """اجرای برنامه"""
        # اتصال به دیتابیس
        if not db.connect():
            messagebox.showerror("خطا", "عدم توانایی در اتصال به پایگاه داده!")
            return
       
        # نمایش لاگین
        self.show_login()
       
        # اجرای loop اصلی
        self.root.mainloop()


if __name__ == "__main__":
    # ایجاد و اجرای برنامه
    app = AlooManagementSystem()
    app.run()