# gui/modules/merchants.py
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from database import db
from config import app_config


class MerchantsModule(tk.Frame):
    """ماژول مدیریت تجار"""
   
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
       
        self.setup_ui()
        self.load_data()
   
    def setup_ui(self):
        """ایجاد رابط کاربری"""
        # فریم اصلی
        main_frame = tk.Frame(self, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        # عنوان
        title_label = tk.Label(
            main_frame,
            text="مدیریت تجار",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(anchor="w", pady=(0, 20))
       
        # فریم جستجو و دکمه‌ها
        top_frame = tk.Frame(main_frame, bg="white")
        top_frame.pack(fill=tk.X, pady=(0, 10))
       
        # جستجو
        search_frame = tk.Frame(top_frame, bg="white")
        search_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
       
        tk.Label(
            search_frame,
            text="جستجو:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white"
        ).pack(side=tk.LEFT, padx=(0, 5))
       
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=30
        )
        self.search_entry.pack(side=tk.LEFT, padx=(0, 10))
        self.search_entry.bind('<KeyRelease>', self.on_search)
       
        # دکمه‌های عملیاتی
        button_frame = tk.Frame(top_frame, bg="white")
        button_frame.pack(side=tk.RIGHT)
       
        buttons = [
            ("➕ جدید", self.add_merchant, app_config.SUCCESS_COLOR),
            ("✏️ ویرایش", self.edit_merchant, app_config.WARNING_COLOR),
            ("🗑️ حذف", self.delete_merchant, app_config.DANGER_COLOR),
            ("🔄 بروزرسانی", self.load_data, app_config.INFO_COLOR),
            ("💰 پرداختی", self.add_payment, "#6f42c1"),
        ]
       
        for text, command, color in buttons:
            btn = tk.Button(
                button_frame,
                text=text,
                command=command,
                bg=color,
                fg="white",
                font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
                relief=tk.FLAT,
                padx=15,
                pady=5,
                cursor="hand2"
            )
            btn.pack(side=tk.LEFT, padx=5)
       
        # Treeview برای نمایش داده‌ها
        self.create_treeview(main_frame)
       
        # فریم اطلاعات
        info_frame = tk.Frame(main_frame, bg="#f8f9fa", bd=1, relief=tk.SUNKEN)
        info_frame.pack(fill=tk.X, pady=(10, 0))
       
        self.info_label = tk.Label(
            info_frame,
            text="تعداد تجار: 0 | کل بدهی: 0 افغانی",
            font=(app_config.FONT_NAME, 10),
            bg="#f8f9fa",
            fg="#666"
        )
        self.info_label.pack(pady=5)
   
    def create_treeview(self, parent):
        """ایجاد Treeview برای نمایش داده‌ها"""
        # ایجاد فریم برای Treeview و scrollbar
        tree_frame = tk.Frame(parent, bg="white")
        tree_frame.pack(fill=tk.BOTH, expand=True)
       
        # ایجاد Treeview
        columns = ('ID', 'نام', 'تلفن', 'آدرس', 'وضعیت', 'بدهی (افغانی)', 'تاریخ ثبت')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            height=15,
            selectmode='browse'
        )
       
        # تنظیم ستون‌ها
        column_widths = [50, 150, 100, 200, 80, 100, 120]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor='center')
       
        # افزودن scrollbar
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
       
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(xscrollcommand=hsb.set)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
       
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
       
        # رویداد double-click
        self.tree.bind('<Double-1>', lambda e: self.edit_merchant())
   
    def load_data(self):
        """بارگذاری داده‌ها از دیتابیس"""
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # دریافت داده‌ها
            df = db.get_table_data("merchants")
           
            if df.empty:
                self.info_label.config(text="تعداد تجار: 0 | کل بدهی: 0 افغانی")
                return
           
            total_debt = 0
            # نمایش داده‌ها در Treeview
            for _, row in df.iterrows():
                debt = row['total_debt']
                total_debt += debt if pd.notna(debt) else 0
               
                values = (
                    int(row['merchant_id']),
                    row['merchant_name'],
                    row['phone_number'] or '-',
                    row['address'] or '-',
                    row['status'],
                    f"{debt:,.0f}" if pd.notna(debt) else '0',
                    row['created_date'].strftime('%Y/%m/%d') if pd.notna(row['created_date']) else '-'
                )
                self.tree.insert('', tk.END, values=values)
           
            # به‌روزرسانی اطلاعات
            self.info_label.config(text=f"تعداد تجار: {len(df)} | کل بدهی: {total_debt:,.0f} افغانی")
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")
   
    def on_search(self, event=None):
        """جستجوی داده‌ها"""
        search_text = self.search_var.get().strip()
       
        if not search_text:
            self.load_data()
            return
       
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # جستجو در دیتابیس
            query = """
            SELECT * FROM merchants
            WHERE UPPER(merchant_name) LIKE UPPER(:search)
               OR UPPER(phone_number) LIKE UPPER(:search)
               OR UPPER(address) LIKE UPPER(:search)
            ORDER BY merchant_id
            """
           
            result = db.execute_query(query, (f'%{search_text}%',))
           
            if not result:
                self.info_label.config(text=f"هیچ نتیجه‌ای برای '{search_text}' یافت نشد")
                return
           
            total_debt = 0
            for row in result:
                debt = row[5] if len(row) > 5 else 0
                total_debt += debt if debt else 0
               
                values = (
                    int(row[0]),
                    row[1],
                    row[2] or '-',
                    row[3] or '-',
                    row[4],
                    f"{debt:,.0f}" if debt else '0',
                    row[6].strftime('%Y/%m/%d') if len(row) > 6 and row[6] else '-'
                )
                self.tree.insert('', tk.END, values=values)
           
            self.info_label.config(text=f"تعداد نتایج: {len(result)} | کل بدهی: {total_debt:,.0f} افغانی")
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در جستجو: {str(e)}")
   
    def add_merchant(self):
        """افزودن تاجر جدید"""
        self.show_merchant_dialog()
   
    def edit_merchant(self):
        """ویرایش تاجر انتخاب شده"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("هشدار", "لطفاً یک تاجر را انتخاب کنید")
            return
       
        item = self.tree.item(selected_item[0])
        merchant_id = item['values'][0]
       
        try:
            query = "SELECT * FROM merchants WHERE merchant_id = :id"
            result = db.execute_query(query, (merchant_id,))
           
            if not result:
                messagebox.showerror("خطا", "تاجر یافت نشد")
                return
           
            self.show_merchant_dialog(result[0])
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در دریافت اطلاعات: {str(e)}")
   
    def delete_merchant(self):
        """حذف تاجر انتخاب شده"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("هشدار", "لطفاً یک تاجر را انتخاب کنید")
            return
       
        item = self.tree.item(selected_item[0])
        merchant_id = item['values'][0]
        merchant_name = item['values'][1]
       
        if not messagebox.askyesno("تأیید", f"آیا از حذف تاجر '{merchant_name}' اطمینان دارید؟"):
            return
       
        try:
            # بررسی وجود فروش مرتبط
            check_query = "SELECT COUNT(*) FROM sales WHERE merchant_id = :id"
            count = db.execute_query(check_query, (merchant_id,))[0][0]
           
            if count > 0:
                if not messagebox.askyesno("هشدار",
                    f"این تاجر {count} فروش ثبت شده دارد. آیا باز هم می‌خواهید حذف کنید؟"):
                    return
           
            # حذف تاجر
            delete_query = "DELETE FROM merchants WHERE merchant_id = :id"
            affected = db.execute_update(delete_query, (merchant_id,))
           
            if affected > 0:
                messagebox.showinfo("موفقیت", "تاجر با موفقیت حذف شد")
                self.load_data()
            else:
                messagebox.showerror("خطا", "خطا در حذف تاجر")
               
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف تاجر: {str(e)}")
   
    def add_payment(self):
        """ثبت پرداخت از تاجر"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("هشدار", "لطفاً یک تاجر را انتخاب کنید")
            return
       
        item = self.tree.item(selected_item[0])
        merchant_id = item['values'][0]
        merchant_name = item['values'][1]
        debt = float(item['values'][5].replace(',', '')) if item['values'][5] != '-' else 0
       
        if debt <= 0:
            messagebox.showinfo("اطلاع", "این تاجر بدهی ندارد")
            return
       
        self.show_payment_dialog(merchant_id, merchant_name, debt)
   
    def show_merchant_dialog(self, merchant_data=None):
        """نمایش دیالوگ برای افزودن/ویرایش تاجر"""
        dialog = tk.Toplevel(self)
        dialog.title("تاجر جدید" if not merchant_data else "ویرایش تاجر")
        dialog.geometry("500x450")
        dialog.resizable(False, False)
        dialog.configure(bg="white")
        dialog.transient(self)
        dialog.grab_set()
       
        # فریم اصلی
        main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
       
        # عنوان
        title_text = "اطلاعات تاجر جدید" if not merchant_data else "ویرایش اطلاعات تاجر"
        title_label = tk.Label(
            main_frame,
            text=title_text,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(0, 20))
       
        # فرم ورود اطلاعات
        form_frame = tk.Frame(main_frame, bg="white")
        form_frame.pack(fill=tk.X)
       
        # نام تاجر
        tk.Label(
            form_frame,
            text="نام تاجر *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=5)
       
        name_var = tk.StringVar(value=merchant_data[1] if merchant_data else "")
        name_entry = ttk.Entry(form_frame, textvariable=name_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        name_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # شماره تلفن
        tk.Label(
            form_frame,
            text="شماره تلفن:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=1, column=0, sticky="w", pady=5)
       
        phone_var = tk.StringVar(value=merchant_data[2] if merchant_data else "")
        phone_entry = ttk.Entry(form_frame, textvariable=phone_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        phone_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # آدرس
        tk.Label(
            form_frame,
            text="آدرس:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=2, column=0, sticky="w", pady=5)
       
        address_text = tk.Text(form_frame, height=4, width=30, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        address_text.grid(row=2, column=1, sticky="ew", pady=5, padx=(10, 0))
        if merchant_data and merchant_data[3]:
            address_text.insert("1.0", merchant_data[3])
       
        # وضعیت
        tk.Label(
            form_frame,
            text="وضعیت:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=3, column=0, sticky="w", pady=5)
       
        status_var = tk.StringVar(value=merchant_data[4] if merchant_data else "ACTIVE")
        status_combo = ttk.Combobox(
            form_frame,
            textvariable=status_var,
            values=["ACTIVE", "INACTIVE"],
            state="readonly",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        status_combo.grid(row=3, column=1, sticky="w", pady=5, padx=(10, 0))
       
        # بدهی (فقط نمایش، غیر قابل ویرایش)
        if merchant_data:
            tk.Label(
                form_frame,
                text="بدهی فعلی:",
                font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
                bg="white",
                anchor="w"
            ).grid(row=4, column=0, sticky="w", pady=5)
           
            debt = merchant_data[5] if len(merchant_data) > 5 else 0
            tk.Label(
                form_frame,
                text=f"{debt:,.0f} افغانی",
                font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
                bg="white",
                fg=app_config.DANGER_COLOR if debt > 0 else app_config.SUCCESS_COLOR,
                anchor="w"
            ).grid(row=4, column=1, sticky="w", pady=5, padx=(10, 0))
       
        # تنظیم grid
        form_frame.grid_columnconfigure(1, weight=1)
       
        # فریم دکمه‌ها
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(pady=20)
       
        def save_merchant():
            """ذخیره اطلاعات تاجر"""
            if not name_var.get().strip():
                messagebox.showerror("خطا", "نام تاجر الزامی است")
                name_entry.focus()
                return
           
            try:
                if merchant_data:  # ویرایش
                    query = """
                    UPDATE merchants
                    SET merchant_name = :name,
                        phone_number = :phone,
                        address = :address,
                        status = :status
                    WHERE merchant_id = :id
                    """
                    params = (
                        name_var.get().strip(),
                        phone_var.get().strip() or None,
                        address_text.get("1.0", tk.END).strip() or None,
                        status_var.get(),
                        merchant_data[0]
                    )
                   
                    affected = db.execute_update(query, params)
                    if affected > 0:
                        messagebox.showinfo("موفقیت", "اطلاعات تاجر با موفقیت به‌روزرسانی شد")
                        dialog.destroy()
                        self.load_data()
                    else:
                        messagebox.showerror("خطا", "خطا در به‌روزرسانی اطلاعات")
               
                else:  # افزودن جدید
                    query = """
                    INSERT INTO merchants (
                        merchant_id, merchant_name, phone_number,
                        address, status, created_date
                    ) VALUES (
                        seq_merchants.NEXTVAL, :name, :phone,
                        :address, :status, SYSDATE
                    )
                    """
                    params = (
                        name_var.get().strip(),
                        phone_var.get().strip() or None,
                        address_text.get("1.0", tk.END).strip() or None,
                        status_var.get()
                    )
                   
                    affected = db.execute_update(query, params)
                    if affected > 0:
                        messagebox.showinfo("موفقیت", "تاجر جدید با موفقیت ثبت شد")
                        dialog.destroy()
                        self.load_data()
                    else:
                        messagebox.showerror("خطا", "خطا در ثبت تاجر")
                       
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ذخیره اطلاعات: {str(e)}")
       
        # دکمه ذخیره
        save_button = tk.Button(
            button_frame,
            text="💾 ذخیره",
            command=save_merchant,
            bg=app_config.SUCCESS_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor="hand2"
        )
        save_button.pack(side=tk.LEFT, padx=10)
       
        # دکمه انصراف
        cancel_button = tk.Button(
            button_frame,
            text="❌ انصراف",
            command=dialog.destroy,
            bg=app_config.DANGER_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor="hand2"
        )
        cancel_button.pack(side=tk.LEFT, padx=10)
       
        # فوکوس
        if not merchant_data:
            name_entry.focus()
        else:
            name_entry.select_range(0, tk.END)
            name_entry.focus()
       
        # کلیدهای میانبر
        dialog.bind('<Return>', lambda e: save_merchant())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
   
    def show_payment_dialog(self, merchant_id, merchant_name, total_debt):
        """نمایش دیالوگ برای ثبت پرداخت"""
        dialog = tk.Toplevel(self)
        dialog.title(f"ثبت پرداخت - {merchant_name}")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        dialog.configure(bg="white")
        dialog.transient(self)
        dialog.grab_set()
       
        # فریم اصلی
        main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
       
        # عنوان
        title_label = tk.Label(
            main_frame,
            text="ثبت پرداخت از تاجر",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(0, 20))
       
        # اطلاعات تاجر
        # اطلاعات تاجر
        info_frame = tk.Frame(main_frame, bg="#f8f9fa", bd=1, relief=tk.SUNKEN, padx=10, pady=10)
        info_frame.pack(fill=tk.X, pady=(0, 20))
       
        tk.Label(
            info_frame,
            text=f"تاجر: {merchant_name}",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            bg="#f8f9fa",
            anchor="w"
        ).pack(anchor="w")
       
        tk.Label(
            info_frame,
            text=f"کل بدهی: {total_debt:,.0f} افغانی",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="#f8f9fa",
            fg=app_config.DANGER_COLOR,
            anchor="w"
        ).pack(anchor="w", pady=(5, 0))
       
        # فرم پرداخت
        form_frame = tk.Frame(main_frame, bg="white")
        form_frame.pack(fill=tk.X)
       
        # مبلغ پرداختی
        tk.Label(
            form_frame,
            text="مبلغ پرداختی *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=5)
       
        amount_var = tk.StringVar()
        amount_entry = ttk.Entry(form_frame, textvariable=amount_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        amount_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # تاریخ پرداخت
        tk.Label(
            form_frame,
            text="تاریخ پرداخت:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=1, column=0, sticky="w", pady=5)
       
        from datetime import datetime
        date_var = tk.StringVar(value=datetime.now().strftime("%Y/%m/%d"))
        date_entry = ttk.Entry(form_frame, textvariable=date_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        date_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # توضیحات
        tk.Label(
            form_frame,
            text="توضیحات:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=2, column=0, sticky="w", pady=5)
       
        notes_text = tk.Text(form_frame, height=3, width=30, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        notes_text.grid(row=2, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # تنظیم grid
        form_frame.grid_columnconfigure(1, weight=1)
       
        # فریم دکمه‌ها
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(pady=20)
       
        def save_payment():
            """ذخیره پرداخت"""
            try:
                amount = float(amount_var.get().strip().replace(',', ''))
                if amount <= 0:
                    messagebox.showerror("خطا", "مبلغ پرداختی باید بزرگتر از صفر باشد")
                    amount_entry.focus()
                    return
               
                if amount > total_debt:
                    messagebox.showwarning("هشدار", "مبلغ پرداختی بیشتر از بدهی تاجر است")
               
                # دریافت فروش‌های قرضی تاجر
                query = """
                SELECT sale_id, total_amount, payment_status
                FROM sales
                WHERE merchant_id = :merchant_id
                AND payment_method = 'قرض'
                AND payment_status = 'PENDING'
                ORDER BY sale_date
                """
               
                sales = db.execute_query(query, (merchant_id,))
               
                if not sales:
                    messagebox.showwarning("هشدار", "هیچ فروش قرضی پرداخت نشده برای این تاجر وجود ندارد")
                    return
               
                # تقسیم پرداخت بین فروش‌ها
                remaining = amount
                for sale in sales:
                    if remaining <= 0:
                        break
                   
                    sale_id, sale_amount, _ = sale
                    payment_amount = min(remaining, sale_amount)
                   
                    # ثبت پرداخت
                    payment_query = """
                    INSERT INTO merchant_payments (
                        payment_id, sale_id, payment_date, amount_paid, notes
                    ) VALUES (
                        seq_merchant_payments.NEXTVAL, :sale_id, TO_DATE(:payment_date, 'YYYY/MM/DD'),
                        :amount, :notes
                    )
                    """
                   
                    db.execute_update(payment_query, (
                        sale_id,
                        date_var.get(),
                        payment_amount,
                        notes_text.get("1.0", tk.END).strip() or None
                    ))
                   
                    # به‌روزرسانی وضعیت فروش
                    update_query = """
                    UPDATE sales
                    SET payment_status = CASE
                        WHEN total_amount <= (SELECT COALESCE(SUM(amount_paid), 0)
                                             FROM merchant_payments
                                             WHERE sale_id = :sale_id)
                        THEN 'COMPLETED'
                        ELSE 'PENDING'
                    END
                    WHERE sale_id = :sale_id
                    """
                   
                    db.execute_update(update_query, (sale_id, sale_id))
                   
                    remaining -= payment_amount
               
                messagebox.showinfo("موفقیت", f"پرداخت {amount:,.0f} افغانی با موفقیت ثبت شد")
                dialog.destroy()
                self.load_data()
               
            except ValueError:
                messagebox.showerror("خطا", "لطفاً مبلغ را به درستی وارد کنید")
                amount_entry.focus()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ثبت پرداخت: {str(e)}")
       
        # دکمه ذخیره
        save_button = tk.Button(
            button_frame,
            text="💾 ثبت پرداخت",
            command=save_payment,
            bg=app_config.SUCCESS_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor="hand2"
        )
        save_button.pack(side=tk.LEFT, padx=10)
       
        # دکمه انصراف
        cancel_button = tk.Button(
            button_frame,
            text="❌ انصراف",
            command=dialog.destroy,
            bg=app_config.DANGER_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor="hand2"
        )
        cancel_button.pack(side=tk.LEFT, padx=10)
       
        # فوکوس
        amount_entry.focus()
       
        # کلیدهای میانبر
        dialog.bind('<Return>', lambda e: save_payment())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
