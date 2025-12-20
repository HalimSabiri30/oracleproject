# gui/modules/suppliers.py
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from database import db
from config import app_config


class SuppliersModule(tk.Frame):
    """ماژول مدیریت فروشندگان"""
   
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
            text="مدیریت فروشندگان",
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
            ("➕ جدید", self.add_supplier, app_config.SUCCESS_COLOR),
            ("✏️ ویرایش", self.edit_supplier, app_config.WARNING_COLOR),
            ("🗑️ حذف", self.delete_supplier, app_config.DANGER_COLOR),
            ("🔄 بروزرسانی", self.load_data, app_config.INFO_COLOR),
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
            text="تعداد فروشندگان: 0",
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
        columns = ('ID', 'نام', 'تلفن', 'آدرس', 'وضعیت', 'تاریخ ثبت')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            height=15,
            selectmode='browse'
        )
       
        # تنظیم ستون‌ها
        column_widths = [50, 150, 100, 200, 80, 120]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor='center')
       
        # افزودن scrollbar عمودی
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
       
        # افزودن scrollbar افقی
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(xscrollcommand=hsb.set)
       
        # قرار دادن Treeview و scrollbar‌ها
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
       
        # تنظیم grid
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
       
        # رویداد double-click برای ویرایش
        self.tree.bind('<Double-1>', lambda e: self.edit_supplier())
   
    def load_data(self):
        """بارگذاری داده‌ها از دیتابیس"""
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # دریافت داده‌ها
            df = db.get_table_data("suppliers")
           
            if df.empty:
                messagebox.showinfo("اطلاع", "داده‌ای برای نمایش وجود ندارد")
                self.info_label.config(text="تعداد فروشندگان: 0")
                return
           
            # نمایش داده‌ها در Treeview
            for _, row in df.iterrows():
                values = (
                    int(row['supplier_id']),
                    row['supplier_name'],
                    row['phone_number'] or '-',
                    row['address'] or '-',
                    row['status'],
                    row['created_date'].strftime('%Y/%m/%d') if pd.notna(row['created_date']) else '-'
                )
                self.tree.insert('', tk.END, values=values)
           
            # به‌روزرسانی اطلاعات
            self.info_label.config(text=f"تعداد فروشندگان: {len(df)}")
           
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
            SELECT * FROM suppliers
            WHERE UPPER(supplier_name) LIKE UPPER(:search)
               OR UPPER(phone_number) LIKE UPPER(:search)
               OR UPPER(address) LIKE UPPER(:search)
            ORDER BY supplier_id
            """
           
            result = db.execute_query(query, (f'%{search_text}%',))
           
            if not result:
                self.info_label.config(text=f"هیچ نتیجه‌ای برای '{search_text}' یافت نشد")
                return
           
            # نمایش نتایج
            for row in result:
                values = (
                    int(row[0]),  # supplier_id
                    row[1],       # supplier_name
                    row[2] or '-', # phone_number
                    row[3] or '-', # address
                    row[4],       # status
                    row[5].strftime('%Y/%m/%d') if row[5] else '-'  # created_date
                )
                self.tree.insert('', tk.END, values=values)
           
            self.info_label.config(text=f"تعداد نتایج: {len(result)}")
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در جستجو: {str(e)}")
   
    def add_supplier(self):
        """افزودن فروشنده جدید"""
        self.show_supplier_dialog()
   
    def edit_supplier(self):
        """ویرایش فروشنده انتخاب شده"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("هشدار", "لطفاً یک فروشنده را انتخاب کنید")
            return
       
        # دریافت داده‌های فروشنده انتخاب شده
        item = self.tree.item(selected_item[0])
        supplier_id = item['values'][0]
       
        # دریافت اطلاعات کامل از دیتابیس
        try:
            query = "SELECT * FROM suppliers WHERE supplier_id = :id"
            result = db.execute_query(query, (supplier_id,))
           
            if not result:
                messagebox.showerror("خطا", "فروشنده یافت نشد")
                return
           
            supplier_data = result[0]
            self.show_supplier_dialog(supplier_data)
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در دریافت اطلاعات: {str(e)}")
   
    def delete_supplier(self):
        """حذف فروشنده انتخاب شده"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("هشدار", "لطفاً یک فروشنده را انتخاب کنید")
            return
       
        item = self.tree.item(selected_item[0])
        supplier_id = item['values'][0]
        supplier_name = item['values'][1]
       
        if not messagebox.askyesno("تأیید", f"آیا از حذف فروشنده '{supplier_name}' اطمینان دارید؟"):
            return
       
        try:
            # بررسی وجود خرید مرتبط
            check_query = "SELECT COUNT(*) FROM purchases WHERE supplier_id = :id"
            count = db.execute_query(check_query, (supplier_id,))[0][0]
           
            if count > 0:
                if not messagebox.askyesno("هشدار",
                    f"این فروشنده {count} خرید ثبت شده دارد. آیا باز هم می‌خواهید حذف کنید؟"):
                    return
           
            # حذف فروشنده
            delete_query = "DELETE FROM suppliers WHERE supplier_id = :id"
            affected = db.execute_update(delete_query, (supplier_id,))
           
            if affected > 0:
                messagebox.showinfo("موفقیت", "فروشنده با موفقیت حذف شد")
                self.load_data()
            else:
                messagebox.showerror("خطا", "خطا در حذف فروشنده")
               
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف فروشنده: {str(e)}")
   
    def show_supplier_dialog(self, supplier_data=None):
        """نمایش دیالوگ برای افزودن/ویرایش فروشنده"""
        dialog = tk.Toplevel(self)
        dialog.title("فروشنده جدید" if not supplier_data else "ویرایش فروشنده")
        dialog.geometry("500x450")
        dialog.resizable(False, False)
        dialog.configure(bg="white")
       
        # مرکز کردن دیالوگ
        dialog.transient(self)
        dialog.grab_set()
       
        # فریم اصلی
        main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
       
        # عنوان
        title_text = "اطلاعات فروشنده جدید" if not supplier_data else "ویرایش اطلاعات فروشنده"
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
       
        # نام فروشنده
        tk.Label(
            form_frame,
            text="نام فروشنده *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=5)
       
        name_var = tk.StringVar(value=supplier_data[1] if supplier_data else "")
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
       
        phone_var = tk.StringVar(value=supplier_data[2] if supplier_data else "")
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
        if supplier_data and supplier_data[3]:
            address_text.insert("1.0", supplier_data[3])
       
        # وضعیت
        tk.Label(
            form_frame,
            text="وضعیت:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=3, column=0, sticky="w", pady=5)
       
        status_var = tk.StringVar(value=supplier_data[4] if supplier_data else "ACTIVE")
        status_combo = ttk.Combobox(
            form_frame,
            textvariable=status_var,
            values=["ACTIVE", "INACTIVE"],
            state="readonly",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        status_combo.grid(row=3, column=1, sticky="w", pady=5, padx=(10, 0))
       
        # تنظیم grid
        form_frame.grid_columnconfigure(1, weight=1)
       
        # فریم دکمه‌ها
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(pady=20)
       
        def save_supplier():
            """ذخیره اطلاعات فروشنده"""
            # اعتبارسنجی
            if not name_var.get().strip():
                messagebox.showerror("خطا", "نام فروشنده الزامی است")
                name_entry.focus()
                return
           
            try:
                if supplier_data:  # ویرایش
                    query = """
                    UPDATE suppliers
                    SET supplier_name = :name,
                        phone_number = :phone,
                        address = :address,
                        status = :status
                    WHERE supplier_id = :id
                    """
                    params = (
                        name_var.get().strip(),
                        phone_var.get().strip() or None,
                        address_text.get("1.0", tk.END).strip() or None,
                        status_var.get(),
                        supplier_data[0]
                    )
                   
                    affected = db.execute_update(query, params)
                    if affected > 0:
                        messagebox.showinfo("موفقیت", "اطلاعات فروشنده با موفقیت به‌روزرسانی شد")
                        dialog.destroy()
                        self.load_data()
                    else:
                        messagebox.showerror("خطا", "خطا در به‌روزرسانی اطلاعات")
               
                else:  # افزودن جدید
                    query = """
                    INSERT INTO suppliers (
                        supplier_id, supplier_name, phone_number,
                        address, status, created_date
                    ) VALUES (
                        seq_suppliers.NEXTVAL, :name, :phone,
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
                        messagebox.showinfo("موفقیت", "فروشنده جدید با موفقیت ثبت شد")
                        dialog.destroy()
                        self.load_data()
                    else:
                        messagebox.showerror("خطا", "خطا در ثبت فروشنده")
                       
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ذخیره اطلاعات: {str(e)}")
       
        # دکمه ذخیره
        save_button = tk.Button(
            button_frame,
            text="💾 ذخیره",
            command=save_supplier,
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
       
        # تنظیم فوکوس
        if not supplier_data:
            name_entry.focus()
        else:
            name_entry.select_range(0, tk.END)
            name_entry.focus()
       
        # کلیدهای میانبر
        dialog.bind('<Return>', lambda e: save_supplier())
        dialog.bind('<Escape>', lambda e: dialog.destroy())