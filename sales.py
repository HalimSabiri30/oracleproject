# gui/modules/sales.py
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from database import db
from config import app_config
from datetime import datetime


class SalesModule(tk.Frame):
    """ماژول ثبت فروش"""
   
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
       
        self.setup_ui()
        self.load_merchants()
        self.load_products()
        self.load_data()
   
    def setup_ui(self):
        """ایجاد رابط کاربری"""
        # فریم اصلی با دو بخش
        main_frame = tk.Frame(self, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        # بخش بالایی - فرم ثبت فروش
        top_frame = tk.LabelFrame(
            main_frame,
            text="📤 ثبت فروش جدید",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR,
            bd=1,
            relief=tk.RAISED
        )
        top_frame.pack(fill=tk.X, pady=(0, 10))
       
        self.create_sale_form(top_frame)
       
        # بخش پایینی - لیست فروش‌ها
        bottom_frame = tk.LabelFrame(
            main_frame,
            text="📋 تاریخچه فروش‌ها",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR,
            bd=1,
            relief=tk.RAISED
        )
        bottom_frame.pack(fill=tk.BOTH, expand=True)
       
        self.create_sales_list(bottom_frame)
   
    def create_sale_form(self, parent):
        """ایجاد فرم ثبت فروش"""
        form_frame = tk.Frame(parent, bg="white", padx=20, pady=20)
        form_frame.pack(fill=tk.X)
       
        # ردیف اول
        row1_frame = tk.Frame(form_frame, bg="white")
        row1_frame.pack(fill=tk.X, pady=(0, 15))
       
        # تاجر
        tk.Label(
            row1_frame,
            text="تاجر *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).pack(side=tk.LEFT, padx=(0, 10))
       
        self.merchant_var = tk.StringVar()
        self.merchant_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.merchant_var,
            state="readonly",
            width=30,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        self.merchant_combo.pack(side=tk.LEFT, padx=(0, 20))
       
        # محصول
        tk.Label(
            row1_frame,
            text="محصول *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).pack(side=tk.LEFT, padx=(0, 10))
       
        self.product_var = tk.StringVar()
        self.product_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.product_var,
            state="readonly",
            width=30,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        self.product_combo.pack(side=tk.LEFT)
       
        # ردیف دوم
        row2_frame = tk.Frame(form_frame, bg="white")
        row2_frame.pack(fill=tk.X, pady=(0, 15))
       
        # تاریخ فروش
        tk.Label(
            row2_frame,
            text="تاریخ فروش:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).pack(side=tk.LEFT, padx=(0, 10))
       
        from datetime import datetime
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y/%m/%d"))
        date_entry = ttk.Entry(
            row2_frame,
            textvariable=self.date_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=15
        )
        date_entry.pack(side=tk.LEFT, padx=(0, 20))
       
        # مقدار (سیر)
        tk.Label(
            row2_frame,
            text="مقدار (سیر) *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).pack(side=tk.LEFT, padx=(0, 10))
       
        self.quantity_var = tk.StringVar()
        quantity_entry = ttk.Entry(
            row2_frame,
            textvariable=self.quantity_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=15
        )
        quantity_entry.pack(side=tk.LEFT, padx=(0, 20))
       
        # قیمت هر سیر
        tk.Label(
            row2_frame,
            text="قیمت هر سیر *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).pack(side=tk.LEFT, padx=(0, 10))
       
        self.price_var = tk.StringVar()
        price_entry = ttk.Entry(
            row2_frame,
            textvariable=self.price_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=15
        )
        price_entry.pack(side=tk.LEFT)
       
        # ردیف سوم
        row3_frame = tk.Frame(form_frame, bg="white")
        row3_frame.pack(fill=tk.X, pady=(0, 15))
       
        # روش پرداخت
        tk.Label(
            row3_frame,
            text="روش پرداخت *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).pack(side=tk.LEFT, padx=(0, 10))
       
        self.payment_var = tk.StringVar(value="نقدی")
        payment_combo = ttk.Combobox(
            row3_frame,
            textvariable=self.payment_var,
            values=["نقدی", "قرض"],
            state="readonly",
            width=15,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        payment_combo.pack(side=tk.LEFT, padx=(0, 20))
       
        # توضیحات
        tk.Label(
            row3_frame,
            text="توضیحات:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).pack(side=tk.LEFT, padx=(0, 10))
       
        self.notes_var = tk.StringVar()
        notes_entry = ttk.Entry(
            row3_frame,
            textvariable=self.notes_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=40
        )
        notes_entry.pack(side=tk.LEFT)
       
        # ردیف چهارم - محاسبات و موجودی
        row4_frame = tk.Frame(form_frame, bg="#f8f9fa", bd=1, relief=tk.SUNKEN, padx=10, pady=10)
        row4_frame.pack(fill=tk.X, pady=(0, 15))
  # موجودی فعلی
        self.inventory_var = tk.StringVar(value="نامشخص")
        tk.Label(
            row4_frame,
            text="موجودی فعلی:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="#f8f9fa",
            anchor="w"
        ).grid(row=0, column=0, sticky="w")
       
        tk.Label(
            row4_frame,
            textvariable=self.inventory_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            bg="#f8f9fa",
            fg=app_config.INFO_COLOR
        ).grid(row=0, column=1, sticky="w", padx=(10, 20))
       
        # محاسبه مبلغ کل
        self.total_amount_var = tk.StringVar(value="0")
        tk.Label(
            row4_frame,
            text="مبلغ کل:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="#f8f9fa",
            anchor="w"
        ).grid(row=0, column=2, sticky="w")
       
        tk.Label(
            row4_frame,
            textvariable=self.total_amount_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            bg="#f8f9fa",
            fg=app_config.SUCCESS_COLOR
        ).grid(row=0, column=3, sticky="w", padx=(10, 0)) # دکمه محاسبه و بررسی موجودی
        calc_button = tk.Button(
            row4_frame,
            text="🧮 محاسبه و بررسی",
            command=self.calculate_and_check,
            bg=app_config.INFO_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=15,
            pady=5,
            cursor="hand2"
        )
        calc_button.grid(row=0, column=4, padx=(20, 0))
       
        row4_frame.grid_columnconfigure(1, weight=1)
       
        # دکمه ثبت
        button_frame = tk.Frame(form_frame, bg="white")
        button_frame.pack()
       
        register_button = tk.Button(
            button_frame,
            text="✅ ثبت فروش",
            command=self.register_sale,
            bg=app_config.SUCCESS_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor="hand2"
        )
        register_button.pack(side=tk.LEFT, padx=10)
       
        clear_button = tk.Button(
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
        )
        clear_button.pack(side=tk.LEFT, padx=10)
       
        # رویدادهای تغییر
        quantity_entry.bind('<KeyRelease>', lambda e: self.calculate_total())
        price_entry.bind('<KeyRelease>', lambda e: self.calculate_total())
        self.product_combo.bind('<<ComboboxSelected>>', self.on_product_selected)
   
    def create_sales_list(self, parent):
        """ایجاد لیست فروش‌ها"""
        # فریم جستجو
        search_frame = tk.Frame(parent, bg="white", padx=10, pady=10)
        search_frame.pack(fill=tk.X)
       
        tk.Label(
            search_frame,
            text="جستجو:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white"
        ).pack(side=tk.LEFT, padx=(0, 5))
       
        self.list_search_var = tk.StringVar()
        list_search_entry = ttk.Entry(
            search_frame,
            textvariable=self.list_search_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=30
        )
        list_search_entry.pack(side=tk.LEFT, padx=(0, 10))
        list_search_entry.bind('<KeyRelease>', self.on_list_search)
       
        # فیلتر وضعیت پرداخت
        tk.Label(
            search_frame,
            text="وضعیت پرداخت:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white"
        ).pack(side=tk.LEFT, padx=(20, 5))
       
        self.status_filter_var = tk.StringVar(value="همه")
        status_filter_combo = ttk.Combobox(
            search_frame,
            textvariable=self.status_filter_var,
            values=["همه", "پرداخت شده", "در انتظار"],
            state="readonly",
            width=12,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        status_filter_combo.pack(side=tk.LEFT, padx=(0, 10))
        status_filter_combo.bind('<<ComboboxSelected>>', lambda e: self.on_list_search())
       
        # دکمه‌ها
        refresh_button = tk.Button(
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
        )
        refresh_button.pack(side=tk.LEFT, padx=5)
       
        # Treeview
        tree_frame = tk.Frame(parent, bg="white", padx=10, pady=(0, 10))
        tree_frame.pack(fill=tk.BOTH, expand=True)
       
        columns = ('ID', 'تاریخ', 'تاجر', 'محصول', 'مقدار (سیر)', 'قیمت/سیر', 'مبلغ کل', 'پرداخت', 'وضعیت')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            height=12
        )
       
        column_widths = [50, 100, 120, 120, 80, 80, 100, 70, 80]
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
        info_frame = tk.Frame(parent, bg="#f8f9fa", bd=1, relief=tk.SUNKEN, padx=10, pady=5)
        info_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
       
        self.info_label = tk.Label(
            info_frame,
            text="تعداد فروش‌ها: 0 | مجموع مبلغ: 0 افغانی",
            font=(app_config.FONT_NAME, 10),
            bg="#f8f9fa",
            fg="#666"
        )
        self.info_label.pack()
   
    def load_merchants(self):
        """بارگذاری لیست تجار"""
        try:
            query = "SELECT merchant_id, merchant_name FROM merchants WHERE status = 'ACTIVE' ORDER BY merchant_name"
            result = db.execute_query(query)
           
            merchants = [f"{name} (ID: {id})" for id, name in result]
            self.merchant_combo['values'] = merchants
           
        except Exception as e:
            print(f"خطا در بارگذاری تجار: {str(e)}")
   
    def load_products(self):
        """بارگذاری لیست محصولات"""
        try:
            query = """
            SELECT p.product_id, p.product_name, pt.type_name
            FROM products p
            JOIN product_types pt ON p.product_type_id = pt.product_type_id
            WHERE p.is_active = 'Y'
            ORDER BY p.product_name
            """
            result = db.execute_query(query)
           
            products = [f"{name} ({type})" for id, name, type in result]
            self.product_combo['values'] = products
           
        except Exception as e:
            print(f"خطا در بارگذاری محصولات: {str(e)}")
   
    def on_product_selected(self, event=None):
        """هنگام انتخاب محصول"""
        product_str = self.product_var.get()
        if not product_str:
            return
       
        try:
            # استخراج نام محصول
            product_name = product_str.split(' (')[0]
           
            # دریافت قیمت فروش
            query = """
            SELECT current_sell_price
            FROM products
            WHERE product_name = :name AND is_active = 'Y'
            """
            result = db.execute_query(query, (product_name,))
           
            if result and result[0][0]:
                self.price_var.set(str(result[0][0]))
           
            # دریافت موجودی
            self.check_inventory()
           
        except Exception as e:
            print(f"خطا در دریافت اطلاعات محصول: {str(e)}")
   
    def check_inventory(self):
        """بررسی موجودی محصول انتخاب شده"""
        product_str = self.product_var.get()
        if not product_str:
            self.inventory_var.set("نامشخص")
            return
       
        try:
            product_name = product_str.split(' (')[0]
           
            # دریافت product_id
            query = "SELECT product_id FROM products WHERE product_name = :name"
            result = db.execute_query(query, (product_name,))
           
            if not result:
                self.inventory_var.set("محصول یافت نشد")
                return
           
            product_id = result[0][0]
           
            # دریافت موجودی
            inventory_query = """
            SELECT quantity_seer
            FROM inventory
            WHERE product_id = :id
            """
            inventory_result = db.execute_query(inventory_query, (product_id,))
           
            if inventory_result and inventory_result[0][0] is not None:
                inventory = inventory_result[0][0]
                self.inventory_var.set(f"{inventory:,.2f} سیر")
            else:
                self.inventory_var.set("۰ سیر")
               
        except Exception as e:
            self.inventory_var.set("خطا در دریافت موجودی")
   
    def calculate_total(self):
        """محاسبه مبلغ کل فروش"""
        try:
            quantity = float(self.quantity_var.get().strip() or 0)
            price = float(self.price_var.get().strip() or 0)
           
            total_amount = quantity * price
            self.total_amount_var.set(f"{total_amount:,.0f} افغانی")
           
        except ValueError:
            self.total_amount_var.set("0 افغانی")
   
    def calculate_and_check(self):
        """محاسبه و بررسی موجودی"""
        self.calculate_total()
        self.check_inventory()
       
        # بررسی کافی بودن موجودی
        try:
            quantity = float(self.quantity_var.get().strip() or 0)
            inventory_text = self.inventory_var.get().replace(' سیر', '').replace(',', '')
           
            if inventory_text != "نامشخص" and inventory_text != "محصول یافت نشد":
                inventory = float(inventory_text)
               
                if quantity > inventory:
                    messagebox.showwarning("هشدار",
                        f"موجودی کافی نیست!\nموجودی فعلی: {inventory:,.2f} سیر\nدرخواستی: {quantity:,.2f} سیر")
       
        except ValueError:
            pass
   
    def register_sale(self):
        """ثبت فروش جدید"""
        # اعتبارسنجی
        if not self.merchant_var.get():
            messagebox.showerror("خطا", "لطفاً تاجر را انتخاب کنید")
            self.merchant_combo.focus()
            return
       
        if not self.product_var.get():
            messagebox.showerror("خطا", "لطفاً محصول را انتخاب کنید")
            self.product_combo.focus()
            return
       
        try:
            quantity = float(self.quantity_var.get().strip() or 0)
            if quantity <= 0:
                messagebox.showerror("خطا", "مقدار باید بزرگتر از صفر باشد")
                return
           
            price = float(self.price_var.get().strip() or 0)
            if price <= 0:
                messagebox.showerror("خطا", "قیمت باید بزرگتر از صفر باشد")
                return
           
            # بررسی موجودی
            inventory_text = self.inventory_var.get().replace(' سیر', '').replace(',', '')
            if inventory_text not in ["نامشخص", "محصول یافت نشد"]:
                inventory = float(inventory_text)
                if quantity > inventory:
                    if not messagebox.askyesno("هشدار",
                        f"موجودی کافی نیست!\nموجودی فعلی: {inventory:,.2f} سیر\nدرخواستی: {quantity:,.2f} سیر\nآیا باز هم ادامه دهید؟"):
                        return
           
            # استخراج ID از رشته
            merchant_str = self.merchant_var.get()
            merchant_id = int(merchant_str.split('(ID: ')[1].rstrip(')'))
           
            product_str = self.product_var.get()
            product_name = product_str.split(' (')[0]
            query = "SELECT product_id FROM products WHERE product_name = :name"
            result = db.execute_query(query, (product_name,))
           
            if not result:
                messagebox.showerror("خطا", "محصول انتخاب شده یافت نشد")
                return
           
            product_id = result[0][0]
           
            # محاسبه مبلغ کل
            total_amount = quantity * price
           
            # تعیین وضعیت پرداخت
            payment_status = 'COMPLETED' if self.payment_var.get() == 'نقدی' else 'PENDING'
           
            # ثبت در دیتابیس
            query = """
            INSERT INTO sales (
                sale_id, merchant_id, product_id, sale_date,
                quantity_seer, price_per_seer, total_amount,
                payment_method, payment_status, notes
            ) VALUES (
                seq_sales.NEXTVAL, :merchant_id, :product_id, TO_DATE(:date, 'YYYY/MM/DD'),
                :quantity, :price, :total_amount,
                :payment_method, :payment_status, :notes
            )
            """
           
            params = (
                merchant_id,
                product_id,
                self.date_var.get(),
                quantity,
                price,
                total_amount,
                self.payment_var.get(),
                payment_status,
                self.notes_var.get() or None
            )
           
            affected = db.execute_update(query, params)
           
            if affected > 0:
                messagebox.showinfo("موفقیت", "فروش با موفقیت ثبت شد")
                self.clear_form()
                self.load_data()
            else:
                messagebox.showerror("خطا", "خطا در ثبت فروش")
               
        except ValueError:
            messagebox.showerror("خطا", "لطفاً مقادیر عددی را به درستی وارد کنید")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ثبت فروش: {str(e)}")
   
    def clear_form(self):
        """پاک کردن فرم"""
        self.merchant_var.set('')
        self.product_var.set('')
        self.quantity_var.set('')
        self.price_var.set('')
        self.notes_var.set('')
        self.inventory_var.set('نامشخص')
        self.total_amount_var.set('0 افغانی')
       
        from datetime import datetime
        self.date_var.set(datetime.now().strftime("%Y/%m/%d"))
        self.payment_var.set('نقدی')
       
        self.merchant_combo.focus()
   
    def load_data(self):
        """بارگذاری لیست فروش‌ها"""
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # دریافت داده‌ها
            query = """
            SELECT
                s.sale_id,
                s.sale_date,
                m.merchant_name,
                p.product_name,
                s.quantity_seer,
                s.price_per_seer,
                s.total_amount,
                s.payment_method,
                s.payment_status
            FROM sales s
            JOIN merchants m ON s.merchant_id = m.merchant_id
            JOIN products p ON s.product_id = p.product_id
            ORDER BY s.sale_date DESC, s.sale_id DESC
            """
           
            result = db.execute_query(query)
           
            if not result:
                self.info_label.config(text="تعداد فروش‌ها: 0 | مجموع مبلغ: 0 افغانی")
                return
           
            total_amount = 0
            for row in result:
                total_amount += row[6] if row[6] else 0
               
                values = (
                    int(row[0]),
                    row[1].strftime('%Y/%m/%d') if row[1] else '-',
                    row[2],
                    row[3],
                    f"{row[4]:,.2f}",
                    f"{row[5]:,.0f}",
                    f"{row[6]:,.0f}",
                    row[7],
                    'پرداخت شده' if row[8] == 'COMPLETED' else 'در انتظار'
                )
                self.tree.insert('', tk.END, values=values)
           
            self.info_label.config(text=f"تعداد فروش‌ها: {len(result)} | مجموع مبلغ: {total_amount:,.0f} افغانی")
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")
   
    def on_list_search(self, event=None):
        """جستجو در لیست فروش‌ها"""
        search_text = self.list_search_var.get().strip()
        status_filter = self.status_filter_var.get()
       
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # ایجاد کوئری جستجو
            base_query = """
            SELECT
                s.sale_id,
                s.sale_date,
                m.merchant_name,
                p.product_name,
                s.quantity_seer,
                s.price_per_seer,
                s.total_amount,
                s.payment_method,
                s.payment_status
            FROM sales s
            JOIN merchants m ON s.merchant_id = m.merchant_id
            JOIN products p ON s.product_id = p.product_id
            WHERE 1=1
            """
           
            params = []
           
            if search_text:
                base_query += """
                AND (UPPER(m.merchant_name) LIKE UPPER(:search)
                     OR UPPER(p.product_name) LIKE UPPER(:search)
                     OR UPPER(s.payment_method) LIKE UPPER(:search))
                """
                params.append(f'%{search_text}%')
           
            if status_filter != "همه":
                status_value = 'COMPLETED' if status_filter == 'پرداخت شده' else 'PENDING'
                base_query += " AND s.payment_status = :status"
                params.append(status_value)
           
            base_query += " ORDER BY s.sale_date DESC, s.sale_id DESC"
           
            result = db.execute_query(base_query, tuple(params) if params else None)
           
            if not result:
                self.info_label.config(text="هیچ نتیجه‌ای یافت نشد")
                return
           
            total_amount = 0
            for row in result:
                total_amount += row[6] if row[6] else 0
               
                values = (
                    int(row[0]),
                    row[1].strftime('%Y/%m/%d') if row[1] else '-',
                    row[2],
                    row[3],
                    f"{row[4]:,.2f}",
                    f"{row[5]:,.0f}",
                    f"{row[6]:,.0f}",
                    row[7],
                    'پرداخت شده' if row[8] == 'COMPLETED' else 'در انتظار'
                )
                self.tree.insert('', tk.END, values=values)
           
            self.info_label.config(text=f"تعداد نتایج: {len(result)} | مجموع مبلغ: {total_amount:,.0f} افغانی")
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در جستجو: {str(e)}")