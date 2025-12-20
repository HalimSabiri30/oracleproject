
# gui/modules/purchases.py
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from database import db
from config import app_config
from datetime import datetime


class PurchasesModule(tk.Frame):
    """ماژول ثبت خرید"""
   
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
       
        self.setup_ui()
        self.load_suppliers()
        self.load_products()
        self.load_data()
   
    def setup_ui(self):
        """ایجاد رابط کاربری"""
        # فریم اصلی با دو بخش
        main_frame = tk.Frame(self, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        # بخش بالایی - فرم ثبت خرید
        top_frame = tk.LabelFrame(
            main_frame,
            text="📥 ثبت خرید جدید",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR,
            bd=1,
            relief=tk.RAISED
        )
        top_frame.pack(fill=tk.X, pady=(0, 10))
       
        self.create_purchase_form(top_frame)
       
        # بخش پایینی - لیست خریدها
        bottom_frame = tk.LabelFrame(
            main_frame,
            text="📋 تاریخچه خریدها",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR,
            bd=1,
            relief=tk.RAISED
        )
        bottom_frame.pack(fill=tk.BOTH, expand=True)
       
        self.create_purchases_list(bottom_frame)
   
    def create_purchase_form(self, parent):
        """ایجاد فرم ثبت خرید"""
        form_frame = tk.Frame(parent, bg="white", padx=20, pady=20)
        form_frame.pack(fill=tk.X)
       
        # ردیف اول
        row1_frame = tk.Frame(form_frame, bg="white")
        row1_frame.pack(fill=tk.X, pady=(0, 15))
       
        # فروشنده
        tk.Label(
            row1_frame,
            text="فروشنده *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).pack(side=tk.LEFT, padx=(0, 10))
       
        self.supplier_var = tk.StringVar()
        self.supplier_combo = ttk.Combobox(
            row1_frame,
            textvariable=self.supplier_var,
            state="readonly",
            width=30,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        self.supplier_combo.pack(side=tk.LEFT, padx=(0, 20))
       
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
       
        # تاریخ خرید
        tk.Label(
            row2_frame,
            text="تاریخ خرید:",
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
       
        # مقدار
        tk.Label(
            row2_frame,
            text="مقدار *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).pack(side=tk.LEFT, padx=(0, 10))
       
        self.quantity_var = tk.StringVar()
        quantity_entry = ttk.Entry(
            row2_frame,
            textvariable=self.quantity_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=10
        )
        quantity_entry.pack(side=tk.LEFT, padx=(0, 10))
       
        # واحد
        self.unit_var = tk.StringVar(value="SEER")
        unit_combo = ttk.Combobox(
            row2_frame,
            textvariable=self.unit_var,
            values=["SEER", "BUJI"],
            state="readonly",
            width=8,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        unit_combo.pack(side=tk.LEFT, padx=(0, 20))
       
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
       
        # ردیف چهارم - محاسبات
        row4_frame = tk.Frame(form_frame, bg="#f8f9fa", bd=1, relief=tk.SUNKEN, padx=10, pady=10)
        row4_frame.pack(fill=tk.X, pady=(0, 15))
       
        # محاسبه مقدار در سیر
        self.quantity_seer_var = tk.StringVar(value="0")
        tk.Label(
            row4_frame,
            text="مقدار در سیر:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="#f8f9fa",
            anchor="w"
        ).grid(row=0, column=0, sticky="w")
       
        tk.Label(
            row4_frame,
            textvariable=self.quantity_seer_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            bg="#f8f9fa",
            fg=app_config.PRIMARY_COLOR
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
        ).grid(row=0, column=3, sticky="w", padx=(10, 0))
       
        # دکمه محاسبه
        calc_button = tk.Button(
            row4_frame,
            text="🧮 محاسبه",
            command=self.calculate_total,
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
            text="✅ ثبت خرید",
            command=self.register_purchase,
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
        unit_combo.bind('<<ComboboxSelected>>', lambda e: self.calculate_total())
   
    def create_purchases_list(self, parent):
        """ایجاد لیست خریدها"""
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
       
        # فیلتر تاریخ
        tk.Label(
            search_frame,
            text="از تاریخ:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white"
        ).pack(side=tk.LEFT, padx=(20, 5))
       
        self.from_date_var = tk.StringVar()
        from_date_entry = ttk.Entry(
            search_frame,
            textvariable=self.from_date_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=12
        )
        from_date_entry.pack(side=tk.LEFT, padx=(0, 5))
       
        tk.Label(
            search_frame,
            text="تا:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white"
        ).pack(side=tk.LEFT, padx=(0, 5))
       
        self.to_date_var = tk.StringVar()
        to_date_entry = ttk.Entry(
            search_frame,
            textvariable=self.to_date_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=12
        )
        to_date_entry.pack(side=tk.LEFT, padx=(0, 10))
       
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
       
        columns = ('ID', 'تاریخ', 'فروشنده', 'محصول', 'مقدار (سیر)', 'قیمت/سیر', 'مبلغ کل', 'پرداخت', 'وضعیت')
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
            text="تعداد خریدها: 0 | مجموع مبلغ: 0 افغانی",
            font=(app_config.FONT_NAME, 10),
            bg="#f8f9fa",
            fg="#666"
        )
        self.info_label.pack()
   
    def load_suppliers(self):
        """بارگذاری لیست فروشندگان"""
        try:
            query = "SELECT supplier_id, supplier_name FROM suppliers WHERE status = 'ACTIVE' ORDER BY supplier_name"
            result = db.execute_query(query)
           
            suppliers = [f"{name} (ID: {id})" for id, name in result]
            self.supplier_combo['values'] = suppliers
           
        except Exception as e:
            print(f"خطا در بارگذاری فروشندگان: {str(e)}")
   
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
   
    def calculate_total(self):
        """محاسبه مبلغ کل خرید"""
        try:
            quantity = float(self.quantity_var.get().strip() or 0)
            price = float(self.price_var.get().strip() or 0)
            unit = self.unit_var.get()
           
            # تبدیل به سیر
            if unit == "BUJI":
                quantity_seer = quantity * 8
            else:
                quantity_seer = quantity
           
            total_amount = quantity_seer * price
           
            self.quantity_seer_var.set(f"{quantity_seer:,.2f}")
            self.total_amount_var.set(f"{total_amount:,.0f} افغانی")
           
        except ValueError:
            self.quantity_seer_var.set("0")
            self.total_amount_var.set("0 افغانی")
   
    def register_purchase(self):
        """ثبت خرید جدید"""
        # اعتبارسنجی
        if not self.supplier_var.get():
            messagebox.showerror("خطا", "لطفاً فروشنده را انتخاب کنید")
            self.supplier_combo.focus()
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
           
            # استخراج ID از رشته
            supplier_str = self.supplier_var.get()
            supplier_id = int(supplier_str.split('(ID: ')[1].rstrip(')'))
           
            product_str = self.product_var.get()
            # پیدا کردن product_id از دیتابیس
            product_name = product_str.split(' (')[0]
            query = "SELECT product_id FROM products WHERE product_name = :name"
            result = db.execute_query(query, (product_name,))
           
            if not result:
                messagebox.showerror("خطا", "محصول انتخاب شده یافت نشد")
                return
           
            product_id = result[0][0]
           
            # محاسبات نهایی
            quantity_seer = float(self.quantity_seer_var.get().replace(',', ''))
            total_amount = quantity_seer * price
           
            # ثبت در دیتابیس
            query = """
            INSERT INTO purchases (
                purchase_id, supplier_id, product_id, purchase_date,
                quantity, unit, quantity_in_seer, price_per_seer,
                total_amount, payment_method, payment_status, notes
            ) VALUES (
                seq_purchases.NEXTVAL, :supplier_id, :product_id, TO_DATE(:date, 'YYYY/MM/DD'),
                :quantity, :unit, :quantity_seer, :price,
                :total_amount, :payment_method, 'PENDING', :notes
            )
            """
           
            params = (
                supplier_id,
                product_id,
                self.date_var.get(),
                quantity,
                self.unit_var.get(),
                quantity_seer,
                price,
                total_amount,
                self.payment_var.get(),
                self.notes_var.get() or None
            )
           
            affected = db.execute_update(query, params)
           
            if affected > 0:
                messagebox.showinfo("موفقیت", "خرید با موفقیت ثبت شد")
                self.clear_form()
                self.load_data()
            else:
                messagebox.showerror("خطا", "خطا در ثبت خرید")
               
        except ValueError:
            messagebox.showerror("خطا", "لطفاً مقادیر عددی را به درستی وارد کنید")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ثبت خرید: {str(e)}")
   
    def clear_form(self):
        """پاک کردن فرم"""
        self.supplier_var.set('')
        self.product_var.set('')
        self.quantity_var.set('')
        self.price_var.set('')
        self.notes_var.set('')
        self.quantity_seer_var.set('0')
        self.total_amount_var.set('0 افغانی')
       
        from datetime import datetime
        self.date_var.set(datetime.now().strftime("%Y/%m/%d"))
        self.unit_var.set('SEER')
        self.payment_var.set('نقدی')
       
        self.supplier_combo.focus()
   
    def load_data(self):
        """بارگذاری لیست خریدها"""
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
              # دریافت داده‌ها
            query = """
            SELECT
                p.purchase_id,
                p.purchase_date,
                s.supplier_name,
                pr.product_name,
                p.quantity_in_seer,
                p.price_per_seer,
                p.total_amount,
                p.payment_method,
                p.payment_status
            FROM purchases p
            JOIN suppliers s ON p.supplier_id = s.supplier_id
            JOIN products pr ON p.product_id = pr.product_id
            ORDER BY p.purchase_date DESC, p.purchase_id DESC
            """
           
            result = db.execute_query(query)
           
            if not result:
                self.info_label.config(text="تعداد خریدها: 0 | مجموع مبلغ: 0 افغانی")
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
           
            self.info_label.config(text=f"تعداد خریدها: {len(result)} | مجموع مبلغ: {total_amount:,.0f} افغانی")
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")
   
    def on_list_search(self, event=None):
        """جستجو در لیست خریدها"""
        search_text = self.list_search_var.get().strip()
        from_date = self.from_date_var.get().strip()
        to_date = self.to_date_var.get().strip()
       
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # ایجاد کوئری جستجو
            base_query = """
            SELECT
                p.purchase_id,
                p.purchase_date,
                s.supplier_name,
                pr.product_name,
                p.quantity_in_seer,
                p.price_per_seer,
                p.total_amount,
                p.payment_method,
                p.payment_status
            FROM purchases p
            JOIN suppliers s ON p.supplier_id = s.supplier_id
            JOIN products pr ON p.product_id = pr.product_id
            WHERE 1=1
            """
           
            params = []
           
            if search_text:
                base_query += """
                AND (UPPER(s.supplier_name) LIKE UPPER(:search)
                     OR UPPER(pr.product_name) LIKE UPPER(:search)
                     OR UPPER(p.payment_method) LIKE UPPER(:search))
                """
                params.append(f'%{search_text}%')
           
            if from_date:
                base_query += " AND p.purchase_date >= TO_DATE(:from_date, 'YYYY/MM/DD')"
                params.append(from_date)
           
            if to_date:
                base_query += " AND p.purchase_date <= TO_DATE(:to_date, 'YYYY/MM/DD')"
                params.append(to_date)
           
            base_query += " ORDER BY p.purchase_date DESC, p.purchase_id DESC"
           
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
