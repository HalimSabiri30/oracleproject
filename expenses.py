# gui/modules/expenses.py
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from database import db
from config import app_config
from datetime import datetime


class ExpensesModule(tk.Frame):
    """ماژول مدیریت مصارف"""
   
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
       
        self.setup_ui()
        self.load_data()
   
    def setup_ui(self):
        """ایجاد رابط کاربری"""
        # فریم اصلی با دو بخش
        main_frame = tk.Frame(self, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        # بخش بالایی - فرم ثبت مصرف
        top_frame = tk.LabelFrame(
            main_frame,
            text="💸 ثبت مصرف جدید",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR,
            bd=1,
            relief=tk.RAISED
        )
        top_frame.pack(fill=tk.X, pady=(0, 10))
       
        self.create_expense_form(top_frame)
       
        # بخش پایینی - لیست مصارف
        bottom_frame = tk.LabelFrame(
            main_frame,
            text="📋 تاریخچه مصارف",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR,
            bd=1,
            relief=tk.RAISED
        )
        bottom_frame.pack(fill=tk.BOTH, expand=True)
       
        self.create_expenses_list(bottom_frame)
   
    def create_expense_form(self, parent):
        """ایجاد فرم ثبت مصرف"""
        form_frame = tk.Frame(parent, bg="white", padx=20, pady=20)
        form_frame.pack(fill=tk.X)
       
        # نوع مصرف
        tk.Label(
            form_frame,
            text="نوع مصرف *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=5)
       
        self.type_var = tk.StringVar()
        type_combo = ttk.Combobox(
            form_frame,
            textvariable=self.type_var,
            values=[
                "اجاره", "حقوق", "آب", "برق", "تلفن", "اینترنت",
                "حمل و نقل", "تعمیرات", "لوازم اداری", "غذا", "دیگر"
            ],
            state="readonly",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        type_combo.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # مبلغ
        tk.Label(
            form_frame,
            text="مبلغ (افغانی) *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=1, column=0, sticky="w", pady=5)
       
        self.amount_var = tk.StringVar()
        amount_entry = ttk.Entry(
            form_frame,
            textvariable=self.amount_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        amount_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # تاریخ
        tk.Label(
            form_frame,
            text="تاریخ:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=2, column=0, sticky="w", pady=5)
       
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y/%m/%d"))
        date_entry = ttk.Entry(
            form_frame,
            textvariable=self.date_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        date_entry.grid(row=2, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # توضیحات
        tk.Label(
            form_frame,
            text="توضیحات:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=3, column=0, sticky="w", pady=5)
       
        self.notes_text = tk.Text(form_frame, height=3, width=30, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        self.notes_text.grid(row=3, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # تنظیم grid
        form_frame.grid_columnconfigure(1, weight=1)
       
        # دکمه‌ها
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
       
        tk.Button(
            button_frame,
            text="✅ ثبت مصرف",
            command=self.register_expense,
            bg=app_config.SUCCESS_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=10)
       
        tk.Button(
            button_frame,
            text="🗑️ پاک کردن فرم",
            command=self.clear_form,
            bg=app_config.DANGER_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=10)
       
        type_combo.focus()
   
    def create_expenses_list(self, parent):
        """ایجاد لیست مصارف"""
        # فریم جستجو
        search_frame = tk.Frame(parent, bg="white", padx=10, pady=10)
        search_frame.pack(fill=tk.X)
       
        tk.Label(
            search_frame,
            text="جستجو:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white"
        ).pack(side=tk.LEFT, padx=(0, 5))
       
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=30
        )
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        search_entry.bind('<KeyRelease>', self.on_search)
       
        # فیلتر تاریخ
        tk.Label(
            search_frame,
            text="ماه:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white"
        ).pack(side=tk.LEFT, padx=(20, 5))
       
        self.month_var = tk.StringVar()
        month_combo = ttk.Combobox(
            search_frame,
            textvariable=self.month_var,
            values=["همه", "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
                   "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"],
            state="readonly",
            width=10,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        month_combo.pack(side=tk.LEFT, padx=(0, 10))
        month_combo.set("همه")
        month_combo.bind('<<ComboboxSelected>>', self.on_filter)
       
        # دکمه‌ها
        tk.Button(
            search_frame,
            text="🔄 بروزرسانی",
            command=self.load_data,
            bg=app_config.INFO_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=15,
            pady=5,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
       
        # Treeview
        tree_frame = tk.Frame(parent, bg="white", padx=10, pady=(0, 10))
        tree_frame.pack(fill=tk.BOTH, expand=True)
       
        columns = ('ID', 'تاریخ', 'نوع مصرف', 'مبلغ', 'توضیحات', 'تاریخ ثبت')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            height=12
        )
       
        column_widths = [50, 100, 120, 100, 150, 120]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor='center')
       
        # Scrollbar
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
       
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(xscrollcommand=hsb.set)
       
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
       
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
       
        # فریم اطلاعات
        self.info_label = tk.Label(
            parent,
            text="",
            font=(app_config.FONT_NAME, 10),
            bg="#f8f9fa",
            fg="#666",
            padx=10,
            pady=5
        )
        self.info_label.pack(fill=tk.X, padx=10, pady=(0, 10))
   
    def register_expense(self):
        """ثبت مصرف جدید"""
        # اعتبارسنجی
        if not self.type_var.get():
            messagebox.showerror("خطا", "لطفاً نوع مصرف را انتخاب کنید")
            return
       
        try:
            amount = float(self.amount_var.get().strip().replace(',', ''))
            if amount <= 0:
                messagebox.showerror("خطا", "مبلغ باید بزرگتر از صفر باشد")
                return
           
            # ثبت در دیتابیس
            query = """
            INSERT INTO daily_expenses (
                expense_id, expense_date, expense_type, amount, description
            ) VALUES (
                seq_daily_expenses.NEXTVAL, TO_DATE(:date, 'YYYY/MM/DD'), :type,
                :amount, :description
            )
            """
           
            params = (
                self.date_var.get(),
                self.type_var.get(),
                amount,
                self.notes_text.get("1.0", tk.END).strip() or None
            )
           
            affected = db.execute_update(query, params)
           
            if affected > 0:
                messagebox.showinfo("موفقیت", f"مصرف {amount:,.0f} افغانی با موفقیت ثبت شد")
                self.clear_form()
                self.load_data()
            else:
                messagebox.showerror("خطا", "خطا در ثبت مصرف")
               
        except ValueError:
            messagebox.showerror("خطا", "لطفاً مبلغ را به صورت عددی وارد کنید")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ثبت مصرف: {str(e)}")
   
    def clear_form(self):
        """پاک کردن فرم"""
        self.type_var.set('')
        self.amount_var.set('')
        self.notes_text.delete("1.0", tk.END)
       
        self.date_var.set(datetime.now().strftime("%Y/%m/%d"))
       
        # فوکوس روی نوع مصرف
        for widget in self.winfo_children():
            if isinstance(widget, ttk.Combobox) and widget.cget('values'):
                widget.focus()
                break
   
    def load_data(self):
        """بارگذاری لیست مصارف"""
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # دریافت داده‌ها
            query = """
            SELECT expense_id, expense_date, expense_type, amount, description, created_date
            FROM daily_expenses
            ORDER BY expense_date DESC, expense_id DESC
            """
           
            result = db.execute_query(query)
           
            if not result:
                self.info_label.config(text="تعداد مصارف: 0 | مجموع مبلغ: 0 افغانی")
                return
           
            total_amount = 0
            for row in result:
                total_amount += row[3] if row[3] else 0
               
                values = (
                    int(row[0]),
                    row[1].strftime('%Y/%m/%d') if row[1] else '-',
                    row[2],
                    f"{row[3]:,.0f} افغانی",
                    row[4] or '-',
                    row[5].strftime('%Y/%m/%d %H:%M') if row[5] else '-'
                )
                self.tree.insert('', tk.END, values=values)
           
            self.info_label.config(text=f"تعداد مصارف: {len(result)} | مجموع مبلغ: {total_amount:,.0f} افغانی")
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")
   
    def on_search(self, event=None):
        """جستجو در لیست مصارف"""
        search_text = self.search_var.get().strip()
       
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # جستجو
            query = """
            SELECT expense_id, expense_date, expense_type, amount, description, created_date
            FROM daily_expenses
            WHERE UPPER(expense_type) LIKE UPPER(:search)
               OR UPPER(description) LIKE UPPER(:search)
            ORDER BY expense_date DESC
            """
           
            result = db.execute_query(query, (f'%{search_text}%',))
           
            if not result:
                self.info_label.config(text=f"هیچ نتیجه‌ای برای '{search_text}' یافت نشد")
                return
           
            total_amount = 0
            for row in result:
                total_amount += row[3] if row[3] else 0
               
                values = (
                    int(row[0]),
                    row[1].strftime('%Y/%m/%d') if row[1] else '-',
                    row[2],
                    f"{row[3]:,.0f} افغانی",
                    row[4] or '-',
                    row[5].strftime('%Y/%m/%d %H:%M') if row[5] else '-'
                )
                self.tree.insert('', tk.END, values=values)
           
            self.info_label.config(text=f"تعداد نتایج: {len(result)} | مجموع مبلغ: {total_amount:,.0f} افغانی")
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در جستجو: {str(e)}")
   
    def on_filter(self, event=None):
        """اعمال فیلتر ماه"""
        month = self.month_var.get()
        if month == "همه":
            self.load_data()
            return
       
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # فیلتر بر اساس ماه
            month_number = ["فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
                          "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"].index(month) + 1
           
            query = """
            SELECT expense_id, expense_date, expense_type, amount, description, created_date
            FROM daily_expenses
            WHERE EXTRACT(MONTH FROM expense_date) = :month
            ORDER BY expense_date DESC
            """
           
            result = db.execute_query(query, (month_number,))
           
            if not result:
                self.info_label.config(text=f"هیچ مصارفی در ماه '{month}' یافت نشد")
                return
           
            total_amount = 0
            for row in result:
                total_amount += row[3] if row[3] else 0
               
                values = (
                    int(row[0]),
                    row[1].strftime('%Y/%m/%d') if row[1] else '-',
                    row[2],
                    f"{row[3]:,.0f} افغانی",
                    row[4] or '-',
                    row[5].strftime('%Y/%m/%d %H:%M') if row[5] else '-'
                )
                self.tree.insert('', tk.END, values=values)
           
            self.info_label.config(text=f"ماه {month}: {len(result)} مصرف | مجموع: {total_amount:,.0f} افغانی")
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در فیلتر: {str(e)}")