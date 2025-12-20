# gui/modules/products.py
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from database import db
from config import app_config


class ProductsModule(tk.Frame):
    """ماژول مدیریت محصولات"""
   
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
       
        self.setup_ui()
        self.load_product_types()
        self.load_data()
   
    def setup_ui(self):
        """ایجاد رابط کاربری"""
        # فریم اصلی
        main_frame = tk.Frame(self, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        # عنوان
        title_label = tk.Label(
            main_frame,
            text="مدیریت محصولات",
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
       
        # فیلتر نوع محصول
        tk.Label(
            search_frame,
            text="نوع محصول:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white"
        ).pack(side=tk.LEFT, padx=(20, 5))
       
        self.type_filter_var = tk.StringVar(value="همه")
        self.type_filter_combo = ttk.Combobox(
            search_frame,
            textvariable=self.type_filter_var,
            state="readonly",
            width=15,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        self.type_filter_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.type_filter_combo.bind('<<ComboboxSelected>>', self.on_filter)
       
        # دکمه‌های عملیاتی
        button_frame = tk.Frame(top_frame, bg="white")
        button_frame.pack(side=tk.RIGHT)
       
        buttons = [
            ("➕ محصول جدید", self.add_product, app_config.SUCCESS_COLOR),
            ("🏷️ انواع محصول", self.manage_types, app_config.INFO_COLOR),
            ("✏️ ویرایش", self.edit_product, app_config.WARNING_COLOR),
            ("🗑️ حذف", self.delete_product, app_config.DANGER_COLOR),
            ("🔄 بروزرسانی", self.load_data, "#6f42c1"),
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
            text="تعداد محصولات: 0",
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
        columns = ('ID', 'نام محصول', 'نوع', 'قیمت خرید', 'قیمت فروش', 'واحد', 'وضعیت', 'تاریخ ثبت')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            height=15,
            selectmode='browse'
        )
       
        # تنظیم ستون‌ها
        column_widths = [50, 150, 100, 80, 80, 60, 70, 120]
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
        self.tree.bind('<Double-1>', lambda e: self.edit_product())
   
    def load_product_types(self):
        """بارگذاری انواع محصولات برای فیلتر"""
        try:
            query = "SELECT type_name FROM product_types ORDER BY type_name"
            result = db.execute_query(query)
           
            types = ["همه"] + [row[0] for row in result]
            self.type_filter_combo['values'] = types
           
        except Exception as e:
            print(f"خطا در بارگذاری انواع محصولات: {str(e)}")
   
    def load_data(self):
        """بارگذاری داده‌ها از دیتابیس"""
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # دریافت داده‌ها
            query = """
            SELECT p.*, pt.type_name
            FROM products p
            JOIN product_types pt ON p.product_type_id = pt.product_type_id
            ORDER BY p.product_id
            """
           
            result = db.execute_query(query)
           
            if not result:
                self.info_label.config(text="تعداد محصولات: 0")
                return
           
            # نمایش داده‌ها در Treeview
            for row in result:
                values = (
                    int(row[0]),  # product_id
                    row[2],       # product_name
                    row[8],       # type_name
                    f"{row[4]:,.0f}" if row[4] else '-',  # current_buy_price
                    f"{row[5]:,.0f}" if row[5] else '-',  # current_sell_price
                    row[3] or '-',  # unit_of_measure
                    'فعال' if row[6] == 'Y' else 'غیرفعال',
                    row[7].strftime('%Y/%m/%d') if row[7] else '-'
                )
                self.tree.insert('', tk.END, values=values)
           
            # به‌روزرسانی اطلاعات
            self.info_label.config(text=f"تعداد محصولات: {len(result)}")
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")
   
    def on_search(self, event=None):
        """جستجوی داده‌ها"""
        search_text = self.search_var.get().strip()
        type_filter = self.type_filter_var.get()
       
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # ایجاد کوئری بر اساس فیلترها
            base_query = """
            SELECT p.*, pt.type_name
            FROM products p
            JOIN product_types pt ON p.product_type_id = pt.product_type_id
            WHERE 1=1
            """
           
            params = []
           
            if search_text:
                base_query += " AND (UPPER(p.product_name) LIKE UPPER(:search) OR UPPER(pt.type_name) LIKE UPPER(:search))"
                params.append(f'%{search_text}%')
           
            if type_filter != "همه":
                base_query += " AND pt.type_name = :type"
                params.append(type_filter)
           
            base_query += " ORDER BY p.product_id"
           
            result = db.execute_query(base_query, tuple(params) if params else None)
           
            if not result:
                self.info_label.config(text=f"هیچ نتیجه‌ای یافت نشد")
                return
           
            for row in result:
                values = (
                    int(row[0]),
                    row[2],
                    row[8],
                    f"{row[4]:,.0f}" if row[4] else '-',
                    f"{row[5]:,.0f}" if row[5] else '-',
                    row[3] or '-',
                    'فعال' if row[6] == 'Y' else 'غیرفعال',
                    row[7].strftime('%Y/%m/%d') if row[7] else '-'
                )
                self.tree.insert('', tk.END, values=values)
           
            self.info_label.config(text=f"تعداد نتایج: {len(result)}")
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در جستجو: {str(e)}")
   
    def on_filter(self, event=None):
        """اعمال فیلتر نوع محصول"""
        self.on_search()
   
    def add_product(self):
        """افزودن محصول جدید"""
        self.show_product_dialog()
   
    def edit_product(self):
        """ویرایش محصول انتخاب شده"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("هشدار", "لطفاً یک محصول را انتخاب کنید")
            return
       
        item = self.tree.item(selected_item[0])
        product_id = item['values'][0]
       
        try:
            query = """
            SELECT p.*, pt.type_name
            FROM products p
            JOIN product_types pt ON p.product_type_id = pt.product_type_id
            WHERE p.product_id = :id
            """
           
            result = db.execute_query(query, (product_id,))
           
            if not result:
                messagebox.showerror("خطا", "محصول یافت نشد")
                return
           
            self.show_product_dialog(result[0])
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در دریافت اطلاعات: {str(e)}")
   
    def delete_product(self):
        """حذف محصول انتخاب شده"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("هشدار", "لطفاً یک محصول را انتخاب کنید")
            return
       
        item = self.tree.item(selected_item[0])
        product_id = item['values'][0]
        product_name = item['values'][1]
       
        if not messagebox.askyesno("تأیید", f"آیا از حذف محصول '{product_name}' اطمینان دارید؟"):
            return
       
        try:
            # بررسی وجود خرید یا فروش مرتبط
            check_query = """
            SELECT
                (SELECT COUNT(*) FROM purchases WHERE product_id = :id) as purchase_count,
                (SELECT COUNT(*) FROM sales WHERE product_id = :id) as sale_count
            FROM dual
            """
           
            result = db.execute_query(check_query, (product_id,))[0]
            purchase_count, sale_count = result
           
            if purchase_count > 0 or sale_count > 0:
                message = f"این محصول در {purchase_count} خرید و {sale_count} فروش استفاده شده است.\n"
                message += "آیا باز هم می‌خواهید غیرفعال کنید؟ (حذف نهایی امکان‌پذیر نیست)"
               
                if messagebox.askyesno("هشدار", message):
                    # غیرفعال کردن محصول
                    update_query = "UPDATE products SET is_active = 'N' WHERE product_id = :id"
                    affected = db.execute_update(update_query, (product_id,))
                   
                    if affected > 0:
                        messagebox.showinfo("موفقیت", "محصول با موفقیت غیرفعال شد")
                        self.load_data()
                return
           
            # حذف محصول
            delete_query = "DELETE FROM products WHERE product_id = :id"
            affected = db.execute_update(delete_query, (product_id,))
           
            if affected > 0:
                messagebox.showinfo("موفقیت", "محصول با موفقیت حذف شد")
                self.load_data()
            else:
                messagebox.showerror("خطا", "خطا در حذف محصول")
               
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف محصول: {str(e)}")
   
    def manage_types(self):
        """مدیریت انواع محصولات"""
        self.show_types_dialog()
   
    def show_product_dialog(self, product_data=None):
        """نمایش دیالوگ برای افزودن/ویرایش محصول"""
        dialog = tk.Toplevel(self)
        dialog.title("محصول جدید" if not product_data else "ویرایش محصول")
        dialog.geometry("500x500")
        dialog.resizable(False, False)
        dialog.configure(bg="white")
        dialog.transient(self)
        dialog.grab_set()
       
        # فریم اصلی
        main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
       
        # عنوان
        title_text = "اطلاعات محصول جدید" if not product_data else "ویرایش اطلاعات محصول"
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
       
        # نام محصول
        tk.Label(
            form_frame,
            text="نام محصول *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=5)
       
        name_var = tk.StringVar(value=product_data[2] if product_data else "")
        name_entry = ttk.Entry(form_frame, textvariable=name_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        name_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # نوع محصول
        tk.Label(
            form_frame,
            text="نوع محصول *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=1, column=0, sticky="w", pady=5)
       
        # دریافت انواع محصولات
        try:
            type_query = "SELECT product_type_id, type_name FROM product_types ORDER BY type_name"
            types = db.execute_query(type_query)
            type_dict = {name: id for id, name in types}
            type_names = [name for _, name in types]
        except:
            type_dict = {}
            type_names = []
       
        self.type_var = tk.StringVar()
        type_combo = ttk.Combobox(
            form_frame,
            textvariable=self.type_var,
            values=type_names,
            state="readonly",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        type_combo.grid(row=1, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        if product_data:
            type_name = product_data[8] if len(product_data) > 8 else ''
            self.type_var.set(type_name)
       
        # واحد اندازه‌گیری
        tk.Label(
            form_frame,
            text="واحد اندازه‌گیری:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=2, column=0, sticky="w", pady=5)
       
        unit_var = tk.StringVar(value=product_data[3] if product_data else "SEER")
        unit_combo = ttk.Combobox(
            form_frame,
            textvariable=unit_var,
            values=["SEER", "BUJI"],
            state="readonly",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        unit_combo.grid(row=2, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # قیمت خرید
        tk.Label(
            form_frame,
            text="قیمت خرید (افغانی):",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=3, column=0, sticky="w", pady=5)
       
        buy_price_var = tk.StringVar(value=str(product_data[4]) if product_data and product_data[4] else "0")
        buy_price_entry = ttk.Entry(form_frame, textvariable=buy_price_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        buy_price_entry.grid(row=3, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # قیمت فروش
        tk.Label(
            form_frame,
            text="قیمت فروش (افغانی):",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=4, column=0, sticky="w", pady=5)
       
        sell_price_var = tk.StringVar(value=str(product_data[5]) if product_data and product_data[5] else "0")
        sell_price_entry = ttk.Entry(form_frame, textvariable=sell_price_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        sell_price_entry.grid(row=4, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # وضعیت
        tk.Label(
            form_frame,
            text="وضعیت:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=5, column=0, sticky="w", pady=5)
       
        status_var = tk.StringVar(value='Y' if (product_data and product_data[6] == 'Y') else 'Y')
        status_combo = ttk.Combobox(
            form_frame,
            textvariable=status_var,
            values=[('Y', 'فعال'), ('N', 'غیرفعال')],
            state="readonly",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        status_combo.grid(row=5, column=1, sticky="w", pady=5, padx=(10, 0))
       
        # تنظیم grid
        form_frame.grid_columnconfigure(1, weight=1)
       
        # فریم دکمه‌ها
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(pady=20)
        def save_product():
            """ذخیره اطلاعات محصول"""
            # اعتبارسنجی
            if not name_var.get().strip():
                messagebox.showerror("خطا", "نام محصول الزامی است")
                name_entry.focus()
                return
           
            if not self.type_var.get():
                messagebox.showerror("خطا", "نوع محصول الزامی است")
                type_combo.focus()
                return
           
            try:
                # دریافت ID نوع محصول
                type_id = type_dict.get(self.type_var.get())
                if not type_id:
                    messagebox.showerror("خطا", "نوع محصول انتخاب شده معتبر نیست")
                    return
               
                buy_price = float(buy_price_var.get().strip().replace(',', ''))
                sell_price = float(sell_price_var.get().strip().replace(',', ''))
               
                if product_data:  # ویرایش
                    query = """
                    UPDATE products
                    SET product_name = :name,
                        product_type_id = :type_id,
                        unit_of_measure = :unit,
                        current_buy_price = :buy_price,
                        current_sell_price = :sell_price,
                        is_active = :status
                    WHERE product_id = :id
                     """ 
                    params = (
                        name_var.get().strip(),
                        type_id,
                        unit_var.get(),
                        buy_price,
                        sell_price,
                        status_var.get(),
                        product_data[0]
                    )
                   
                    affected = db.execute_update(query, params)
                    if affected > 0:
                        messagebox.showinfo("موفقیت", "اطلاعات محصول با موفقیت به‌روزرسانی شد")
                        dialog.destroy()
                        self.load_data()
                    else:
                        messagebox.showerror("خطا", "خطا در به‌روزرسانی اطلاعات")
               
                else:  # افزودن جدید
                    query = """
                    INSERT INTO products (
                        product_id, product_type_id, product_name,
                        unit_of_measure, current_buy_price, current_sell_price,
                        is_active, created_date
                    ) VALUES (
                        seq_products.NEXTVAL, :type_id, :name,
                        :unit, :buy_price, :sell_price,
                        :status, SYSDATE
                    )
                    """
                    params = (
                        type_id,
                        name_var.get().strip(),
                        unit_var.get(),
                        buy_price,
                        sell_price,
                        status_var.get()
                    )
                   
                    affected = db.execute_update(query, params)
                    if affected > 0:
                        messagebox.showinfo("موفقیت", "محصول جدید با موفقیت ثبت شد")
                        dialog.destroy()
                        self.load_data()
                    else:
                        messagebox.showerror("خطا", "خطا در ثبت محصول")
                       
            except ValueError:
                messagebox.showerror("خطا", "لطفاً قیمت‌ها را به صورت عددی وارد کنید")
                buy_price_entry.focus()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ذخیره اطلاعات: {str(e)}")
       
        # دکمه ذخیره
        save_button = tk.Button(
            button_frame,
            text="💾 ذخیره",
            command=save_product,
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
        if not product_data:
            name_entry.focus()
        else:
            name_entry.select_range(0, tk.END)
            name_entry.focus()
       
        # کلیدهای میانبر
        dialog.bind('<Return>', lambda e: save_product())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
   
    def show_types_dialog(self):
        """نمایش دیالوگ مدیریت انواع محصولات"""
        dialog = tk.Toplevel(self)
        dialog.title("مدیریت انواع محصولات")
        dialog.geometry("600x400")
        dialog.configure(bg="white")
        dialog.transient(self)
        dialog.grab_set()
       
        # فریم اصلی
        main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
       
        # عنوان
        title_label = tk.Label(
            main_frame,
            text="مدیریت انواع محصولات",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(0, 20))
       
        # Treeview برای انواع محصولات
        columns = ('ID', 'نام نوع', 'توضیحات', 'تاریخ ثبت')
        tree = ttk.Treeview(
            main_frame,
            columns=columns,
            show='headings',
            height=10
        )
       
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor='center')
       
        # بارگذاری داده‌ها
        try:
            query = "SELECT * FROM product_types ORDER BY product_type_id"
            result = db.execute_query(query)
           
            for row in result:
                tree.insert('', tk.END, values=(
                    row[0],
                    row[1],
                    row[2] or '-',
                    row[3].strftime('%Y/%m/%d') if row[3] else '-'
                ))
        except Exception as e:
            print(f"خطا در بارگذاری انواع محصولات: {str(e)}")
       
        # Scrollbar
        vsb = ttk.Scrollbar(main_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
       
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
       
        # فریم دکمه‌ها
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(fill=tk.X, pady=(20, 0))
       
        def add_type():
            """افزودن نوع جدید"""
            add_dialog = tk.Toplevel(dialog)
            add_dialog.title("افزودن نوع جدید")
            add_dialog.geometry("400x250")
            add_dialog.configure(bg="white")
            add_dialog.transient(dialog)
            add_dialog.grab_set()
           
            # فرم
            form_frame = tk.Frame(add_dialog, bg="white", padx=20, pady=20)
            form_frame.pack(fill=tk.BOTH, expand=True)
           
            tk.Label(
                form_frame,
                text="نام نوع *:",
                font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
                bg="white",
                anchor="w"
            ).pack(anchor="w", pady=(0, 5))
           
            type_name_var = tk.StringVar()
            type_name_entry = ttk.Entry(form_frame, textvariable=type_name_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
            type_name_entry.pack(fill=tk.X, pady=(0, 15))
           
            tk.Label(
                form_frame,
                text="توضیحات:",
                font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
                bg="white",
                anchor="w"
            ).pack(anchor="w", pady=(0, 5))
           
            desc_text = tk.Text(form_frame, height=3, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
            desc_text.pack(fill=tk.X, pady=(0, 20))
           
            def save_type():
                if not type_name_var.get().strip():
                    messagebox.showerror("خطا", "نام نوع الزامی است")
                    return
               
                try:
                    query = """
                    INSERT INTO product_types (product_type_id, type_name, description)
                    VALUES (seq_product_types.NEXTVAL, :name, :desc)
                    """
                   
                    db.execute_update(query, (
                        type_name_var.get().strip(),
                        desc_text.get("1.0", tk.END).strip() or None
                    ))
                   
                    messagebox.showinfo("موفقیت", "نوع جدید با موفقیت ثبت شد")
                    add_dialog.destroy()
                    dialog.destroy()
                    self.load_product_types()
                    self.load_data()
                   
                except Exception as e:
                    messagebox.showerror("خطا", f"خطا در ثبت نوع: {str(e)}")
           
            # دکمه‌ها
            btn_frame = tk.Frame(form_frame, bg="white")
            btn_frame.pack()
           
            tk.Button(
                btn_frame,
                text="💾 ذخیره",
                command=save_type,
                bg=app_config.SUCCESS_COLOR,
                fg="white",
                font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
                relief=tk.FLAT,
                padx=20,
                pady=5,
                cursor="hand2"
            ).pack(side=tk.LEFT, padx=10)
           
            tk.Button(
                btn_frame,
                text="❌ انصراف",
                command=add_dialog.destroy,
                bg=app_config.DANGER_COLOR,
                fg="white",
                font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
                relief=tk.FLAT,
                padx=20,
                pady=5,
                cursor="hand2"
            ).pack(side=tk.LEFT, padx=10)
           
            type_name_entry.focus()
            add_dialog.bind('<Return>', lambda e: save_type())
       
        # دکمه‌ها
        tk.Button(
            button_frame,
            text="➕ افزودن نوع جدید",
            command=add_type,
            bg=app_config.SUCCESS_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=20,
            pady=5,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
       
        tk.Button(
            button_frame,
            text="❌ بستن",
            command=dialog.destroy,
            bg=app_config.DANGER_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=20,
            pady=5,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)    
       
       
        