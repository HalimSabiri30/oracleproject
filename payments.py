# gui/modules/payments.py
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from database import db
from config import app_config
from datetime import datetime


class PaymentsModule(tk.Frame):
    """ماژول مدیریت پرداخت‌ها"""
   
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
       
        # تب‌های مختلف
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        # تب پرداخت به فروشندگان
        self.supplier_tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.supplier_tab, text="💳 پرداخت به فروشندگان")
       
        # تب دریافت از تجار
        self.merchant_tab = tk.Frame(self.notebook, bg="white")
        self.notebook.add(self.merchant_tab, text="💰 دریافت از تجار")
       
        self.setup_supplier_payments()
        self.setup_merchant_payments()
   
    def setup_supplier_payments(self):
        """تنظیمات تب پرداخت به فروشندگان"""
        # فریم اصلی
        main_frame = tk.Frame(self.supplier_tab, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        # عنوان
        title_label = tk.Label(
            main_frame,
            text="پرداخت به فروشندگان",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(anchor="w", pady=(0, 20))
       
        # فریم جستجو
        search_frame = tk.Frame(main_frame, bg="white")
        search_frame.pack(fill=tk.X, pady=(0, 10))
       
        tk.Label(
            search_frame,
            text="جستجوی فروشنده:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white"
        ).pack(side=tk.LEFT, padx=(0, 5))
       
        self.supplier_search_var = tk.StringVar()
        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.supplier_search_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=30
        )
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        search_entry.bind('<KeyRelease>', self.on_supplier_search)
       
        # دکمه بروزرسانی
        tk.Button(
            search_frame,
            text="🔄 بروزرسانی",
            command=self.load_supplier_purchases,
            bg=app_config.INFO_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=15,
            pady=5,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
       
        # Treeview برای خریدهای قرضی
        self.create_supplier_treeview(main_frame)
       
        # فریم اطلاعات
        self.supplier_info_label = tk.Label(
            main_frame,
            text="",
            font=(app_config.FONT_NAME, 10),
            bg="#f8f9fa",
            fg="#666",
            padx=10,
            pady=5
        )
        self.supplier_info_label.pack(fill=tk.X, pady=(10, 0))
       
        # بارگذاری داده‌ها
        self.load_supplier_purchases()
   
    def create_supplier_treeview(self, parent):
        """ایجاد Treeview برای خریدهای قرضی فروشندگان"""
        tree_frame = tk.Frame(parent, bg="white")
        tree_frame.pack(fill=tk.BOTH, expand=True)
       
        columns = ('ID خرید', 'تاریخ', 'فروشنده', 'محصول', 'مقدار', 'مبلغ کل', 'وضعیت')
        self.supplier_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            height=12,
            selectmode='browse'
        )
       
        column_widths = [70, 100, 120, 120, 80, 100, 80]
        for col, width in zip(columns, column_widths):
            self.supplier_tree.heading(col, text=col)
            self.supplier_tree.column(col, width=width, anchor='center')
       
        # Scrollbar
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.supplier_tree.yview)
        self.supplier_tree.configure(yscrollcommand=vsb.set)
       
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.supplier_tree.xview)
        self.supplier_tree.configure(xscrollcommand=hsb.set)
       
        self.supplier_tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
       
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
       
        # دکمه پرداخت
        button_frame = tk.Frame(parent, bg="white")
        button_frame.pack(fill=tk.X, pady=(10, 0))
       
        tk.Button(
            button_frame,
            text="💵 ثبت پرداخت",
            command=self.register_supplier_payment,
            bg=app_config.SUCCESS_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor="hand2"
        ).pack()
   
    def load_supplier_purchases(self):
        """بارگذاری خریدهای قرضی فروشندگان"""
        try:
            # پاک کردن داده‌های قبلی
            for item in self.supplier_tree.get_children():
                self.supplier_tree.delete(item)
           
            # دریافت خریدهای قرضی پرداخت نشده
            query = """
            SELECT
                p.purchase_id,
                p.purchase_date,
                s.supplier_name,
                pr.product_name,
                p.quantity_in_seer,
                p.total_amount,
                p.payment_status
            FROM purchases p
            JOIN suppliers s ON p.supplier_id = s.supplier_id
            JOIN products pr ON p.product_id = pr.product_id
            WHERE p.payment_method = 'قرض'
            AND p.payment_status = 'PENDING'
            ORDER BY p.purchase_date
            """
           
            result = db.execute_query(query)
           
            if not result:
                self.supplier_info_label.config(text="هیچ خرید قرضی پرداخت نشده وجود ندارد")
                return
           
            total_debt = sum(row[5] for row in result if row[5])
           
            for row in result:
                values = (
                    int(row[0]),
                    row[1].strftime('%Y/%m/%d') if row[1] else '-',
                    row[2],
                    row[3],
                    f"{row[4]:,.2f} سیر",
                    f"{row[5]:,.0f} افغانی",
                    'در انتظار'
                )
                self.supplier_tree.insert('', tk.END, values=values)
           
            self.supplier_info_label.config(
                text=f"تعداد خریدهای قرضی: {len(result)} | کل بدهی: {total_debt:,.0f} افغانی"
            )
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")
   
    def on_supplier_search(self, event=None):
        """جستجوی فروشنده"""
        search_text = self.supplier_search_var.get().strip()
       
        try:
            # پاک کردن داده‌های قبلی
            for item in self.supplier_tree.get_children():
                self.supplier_tree.delete(item)
           
            # جستجو
            query = """
            SELECT
                p.purchase_id,
                p.purchase_date,
                s.supplier_name,
                pr.product_name,
                p.quantity_in_seer,
                p.total_amount,
                p.payment_status
            FROM purchases p
            JOIN suppliers s ON p.supplier_id = s.supplier_id
            JOIN products pr ON p.product_id = pr.product_id
            WHERE p.payment_method = 'قرض'
            AND p.payment_status = 'PENDING'
            AND UPPER(s.supplier_name) LIKE UPPER(:search)
            ORDER BY p.purchase_date
            """
           
            result = db.execute_query(query, (f'%{search_text}%',))
           
            if not result:
                self.supplier_info_label.config(text=f"هیچ نتیجه‌ای برای '{search_text}' یافت نشد")
                return
           
            total_debt = sum(row[5] for row in result if row[5])
           
            for row in result:
                values = (
                    int(row[0]),
                    row[1].strftime('%Y/%m/%d') if row[1] else '-',
                    row[2],
                    row[3],
                    f"{row[4]:,.2f} سیر",
                    f"{row[5]:,.0f} افغانی",
                    'در انتظار'
                )
                self.supplier_tree.insert('', tk.END, values=values)
           
            self.supplier_info_label.config(
                text=f"تعداد نتایج: {len(result)} | کل بدهی: {total_debt:,.0f} افغانی"
            )
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در جستجو: {str(e)}")
   
    def register_supplier_payment(self):
        """ثبت پرداخت به فروشنده"""
        selected_item = self.supplier_tree.selection()
        if not selected_item:
            messagebox.showwarning("هشدار", "لطفاً یک خرید را انتخاب کنید")
            return
       
        item = self.supplier_tree.item(selected_item[0])
        purchase_id = item['values'][0]
        supplier_name = item['values'][2]
        total_amount = float(item['values'][5].replace(',', '').replace(' افغانی', ''))
       
        self.show_supplier_payment_dialog(purchase_id, supplier_name, total_amount)
   
    def show_supplier_payment_dialog(self, purchase_id, supplier_name, total_amount):
        """نمایش دیالوگ ثبت پرداخت"""
        dialog = tk.Toplevel(self)
        dialog.title(f"پرداخت به {supplier_name}")
        dialog.geometry("400x350")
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
            text="ثبت پرداخت به فروشنده",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(0, 20))
       
        # اطلاعات خرید
        info_frame = tk.Frame(main_frame, bg="#f8f9fa", bd=1, relief=tk.SUNKEN, padx=10, pady=10)
        info_frame.pack(fill=tk.X, pady=(0, 20))
       
        tk.Label(
            info_frame,
            text=f"فروشنده: {supplier_name}",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            bg="#f8f9fa",
            anchor="w"
        ).pack(anchor="w")
       
        tk.Label(
            info_frame,
            text=f"شماره خرید: {purchase_id}",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="#f8f9fa",
            anchor="w"
        ).pack(anchor="w", pady=(5, 0))
       
        tk.Label(
            info_frame,
            text=f"مبلغ بدهی: {total_amount:,.0f} افغانی",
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
       
        amount_var = tk.StringVar(value=str(total_amount))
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
            try:
                amount = float(amount_var.get().strip().replace(',', ''))
                if amount <= 0:
                    messagebox.showerror("خطا", "مبلغ پرداختی باید بزرگتر از صفر باشد")
                    return
               
                if amount > total_amount:
                    if not messagebox.askyesno("هشدار",
                        f"مبلغ پرداختی ({amount:,.0f}) بیشتر از بدهی ({total_amount:,.0f}) است. ادامه دهید؟"):
                        return
               
                # ثبت پرداخت
                payment_query = """
                INSERT INTO supplier_payments (
                    payment_id, purchase_id, payment_date, amount_paid, notes
                ) VALUES (
                    seq_supplier_payments.NEXTVAL, :purchase_id, TO_DATE(:date, 'YYYY/MM/DD'),
                    :amount, :notes
                )
                """
               
                db.execute_update(payment_query, (
                    purchase_id,
                    date_var.get(),
                    amount,
                    notes_text.get("1.0", tk.END).strip() or None
                ))
               
                # بررسی آیا کل بدهی پرداخت شده
                paid_query = """
                SELECT COALESCE(SUM(amount_paid), 0)
                FROM supplier_payments
                WHERE purchase_id = :purchase_id
                """
                paid_amount = db.execute_query(paid_query, (purchase_id,))[0][0]
               
                # به‌روزرسانی وضعیت خرید
                status = 'COMPLETED' if paid_amount >= total_amount else 'PENDING'
                update_query = "UPDATE purchases SET payment_status = :status WHERE purchase_id = :id"
                db.execute_update(update_query, (status, purchase_id))
               
                messagebox.showinfo("موفقیت", f"پرداخت {amount:,.0f} افغانی با موفقیت ثبت شد")
                dialog.destroy()
                self.load_supplier_purchases()
               
            except ValueError:
                messagebox.showerror("خطا", "لطفاً مبلغ را به درستی وارد کنید")
                amount_entry.focus()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ثبت پرداخت: {str(e)}")
       
        # دکمه‌ها
        tk.Button(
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
        ).pack(side=tk.LEFT, padx=10)
       
        tk.Button(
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
        ).pack(side=tk.LEFT, padx=10)
       
        amount_entry.focus()
        amount_entry.select_range(0, tk.END)
       
        dialog.bind('<Return>', lambda e: save_payment())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
   
    def setup_merchant_payments(self):
        """تنظیمات تب دریافت از تجار"""
        # فریم اصلی
        main_frame = tk.Frame(self.merchant_tab, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        # عنوان
        title_label = tk.Label(
            main_frame,
            text="دریافت از تجار",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(anchor="w", pady=(0, 20))
       
        # فریم جستجو
        search_frame = tk.Frame(main_frame, bg="white")
        search_frame.pack(fill=tk.X, pady=(0, 10))
       
        tk.Label(
            search_frame,
            text="جستجوی تاجر:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white"
        ).pack(side=tk.LEFT, padx=(0, 5))
       
        self.merchant_search_var = tk.StringVar()
        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.merchant_search_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            width=30
        )
        search_entry.pack(side=tk.LEFT, padx=(0, 10))
        search_entry.bind('<KeyRelease>', self.on_merchant_search)
       
        # دکمه بروزرسانی
        tk.Button(
            search_frame,
            text="🔄 بروزرسانی",
            command=self.load_merchant_sales,
            bg=app_config.INFO_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=15,
            pady=5,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
       
        # Treeview برای فروش‌های قرضی
        self.create_merchant_treeview(main_frame)
       
        # فریم اطلاعات
        self.merchant_info_label = tk.Label(
            main_frame,
            text="",
            font=(app_config.FONT_NAME, 10),
            bg="#f8f9fa",
            fg="#666",
            padx=10,
            pady=5
        )
        self.merchant_info_label.pack(fill=tk.X, pady=(10, 0))
       
        # بارگذاری داده‌ها
        self.load_merchant_sales()
   
    def create_merchant_treeview(self, parent):
        """ایجاد Treeview برای فروش‌های قرضی تجار"""
        tree_frame = tk.Frame(parent, bg="white")
        tree_frame.pack(fill=tk.BOTH, expand=True)
       
        columns = ('ID فروش', 'تاریخ', 'تاجر', 'محصول', 'مقدار', 'مبلغ کل', 'وضعیت')
        self.merchant_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            height=12,
            selectmode='browse'
        )
       
        column_widths = [70, 100, 120, 120, 80, 100, 80]
        for col, width in zip(columns, column_widths):
            self.merchant_tree.heading(col, text=col)
            self.merchant_tree.column(col, width=width, anchor='center')
       
        # Scrollbar
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.merchant_tree.yview)
        self.merchant_tree.configure(yscrollcommand=vsb.set)
       
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.merchant_tree.xview)
        self.merchant_tree.configure(xscrollcommand=hsb.set)
       
        self.merchant_tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
       
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
       
        # دکمه دریافت
        button_frame = tk.Frame(parent, bg="white")
        button_frame.pack(fill=tk.X, pady=(10, 0))
       
        tk.Button(
            button_frame,
            text="💵 ثبت دریافت",
            command=self.register_merchant_payment,
            bg=app_config.SUCCESS_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor="hand2"
        ).pack()
   
    def load_merchant_sales(self):
        """بارگذاری فروش‌های قرضی تجار"""
        try:
            # پاک کردن داده‌های قبلی
            for item in self.merchant_tree.get_children():
                self.merchant_tree.delete(item)
           
            # دریافت فروش‌های قرضی پرداخت نشده
            query = """
            SELECT
                s.sale_id,
                s.sale_date,
                m.merchant_name,
                p.product_name,
                s.quantity_seer,
                s.total_amount,
                s.payment_status
            FROM sales s
            JOIN merchants m ON s.merchant_id = m.merchant_id
            JOIN products p ON s.product_id = p.product_id
            WHERE s.payment_method = 'قرض'
            AND s.payment_status = 'PENDING'
            ORDER BY s.sale_date
            """
           
            result = db.execute_query(query)
           
            if not result:
                self.merchant_info_label.config(text="هیچ فروش قرضی پرداخت نشده وجود ندارد")
                return
           
            total_debt = sum(row[5] for row in result if row[5])
           
            for row in result:
                values = (
                    int(row[0]),
                    row[1].strftime('%Y/%m/%d') if row[1] else '-',
                    row[2],
                    row[3],
                    f"{row[4]:,.2f} سیر",
                    f"{row[5]:,.0f} افغانی",
                    'در انتظار'
                )
                self.merchant_tree.insert('', tk.END, values=values)
           
            self.merchant_info_label.config(
                text=f"تعداد فروش‌های قرضی: {len(result)} | کل طلب: {total_debt:,.0f} افغانی"
            )
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")
   
    def on_merchant_search(self, event=None):
        """جستجوی تاجر"""
        search_text = self.merchant_search_var.get().strip()
       
        try:
            # پاک کردن داده‌های قبلی
            for item in self.merchant_tree.get_children():
                self.merchant_tree.delete(item)
           
            # جستجو
            query = """
            SELECT
                s.sale_id,
                s.sale_date,
                m.merchant_name,
                p.product_name,
                s.quantity_seer,
                s.total_amount,
                s.payment_status
            FROM sales s
            JOIN merchants m ON s.merchant_id = m.merchant_id
            JOIN products p ON s.product_id = p.product_id
            WHERE s.payment_method = 'قرض'
            AND s.payment_status = 'PENDING'
            AND UPPER(m.merchant_name) LIKE UPPER(:search)
            ORDER BY s.sale_date
            """
           
            result = db.execute_query(query, (f'%{search_text}%',))
           
            if not result:
                self.merchant_info_label.config(text=f"هیچ نتیجه‌ای برای '{search_text}' یافت نشد")
                return
           
            total_debt = sum(row[5] for row in result if row[5])
           
            for row in result:
                values = (
                    int(row[0]),
                    row[1].strftime('%Y/%m/%d') if row[1] else '-',
                    row[2],
                    row[3],
                    f"{row[4]:,.2f} سیر",
                    f"{row[5]:,.0f} افغانی",
                    'در انتظار'
                )
                self.merchant_tree.insert('', tk.END, values=values)
           
            self.merchant_info_label.config(
                text=f"تعداد نتایج: {len(result)} | کل طلب: {total_debt:,.0f} افغانی"
            )
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در جستجو: {str(e)}")
   
    def register_merchant_payment(self):
        """ثبت دریافت از تاجر"""
        selected_item = self.merchant_tree.selection()
        if not selected_item:
            messagebox.showwarning("هشدار", "لطفاً یک فروش را انتخاب کنید")
            return
       
        item = self.merchant_tree.item(selected_item[0])
        sale_id = item['values'][0]
        merchant_name = item['values'][2]
        total_amount = float(item['values'][5].replace(',', '').replace(' افغانی', ''))
       
        self.show_merchant_payment_dialog(sale_id, merchant_name, total_amount)
   
    def show_merchant_payment_dialog(self, sale_id, merchant_name, total_amount):
        """نمایش دیالوگ ثبت دریافت"""
        dialog = tk.Toplevel(self)
        dialog.title(f"دریافت از {merchant_name}")
        dialog.geometry("400x350")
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
            text="ثبت دریافت از تاجر",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(0, 20))
       
        # اطلاعات فروش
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
            text=f"شماره فروش: {sale_id}",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="#f8f9fa",
            anchor="w"
        ).pack(anchor="w", pady=(5, 0))
       
        tk.Label(
            info_frame,
            text=f"مبلغ طلب: {total_amount:,.0f} افغانی",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="#f8f9fa",
            fg=app_config.SUCCESS_COLOR,
            anchor="w"
        ).pack(anchor="w", pady=(5, 0))
       
        # فرم دریافت
        form_frame = tk.Frame(main_frame, bg="white")
        form_frame.pack(fill=tk.X)
       
        # مبلغ دریافتی
        tk.Label(
            form_frame,
            text="مبلغ دریافتی *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=5)
       
        amount_var = tk.StringVar(value=str(total_amount))
        amount_entry = ttk.Entry(form_frame, textvariable=amount_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        amount_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # تاریخ دریافت
        tk.Label(
            form_frame,
            text="تاریخ دریافت:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=1, column=0, sticky="w", pady=5)
       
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
            try:
                amount = float(amount_var.get().strip().replace(',', ''))
                if amount <= 0:
                    messagebox.showerror("خطا", "مبلغ دریافتی باید بزرگتر از صفر باشد")
                    return
               
                if amount > total_amount:
                    if not messagebox.askyesno("هشدار",
                        f"مبلغ دریافتی ({amount:,.0f}) بیشتر از طلب ({total_amount:,.0f}) است. ادامه دهید؟"):
                        return
               
                # ثبت پرداخت
                payment_query = """
                INSERT INTO merchant_payments (
                    payment_id, sale_id, payment_date, amount_paid, notes
                ) VALUES (
                    seq_merchant_payments.NEXTVAL, :sale_id, TO_DATE(:date, 'YYYY/MM/DD'),
                    :amount, :notes
                )
                """
               
                db.execute_update(payment_query, (
                    sale_id,
                    date_var.get(),
                    amount,
                    notes_text.get("1.0", tk.END).strip() or None
                ))
               
                # بررسی آیا کل طلب دریافت شده
                paid_query = """
                SELECT COALESCE(SUM(amount_paid), 0)
                FROM merchant_payments
                WHERE sale_id = :sale_id
                """
                paid_amount = db.execute_query(paid_query, (sale_id,))[0][0]
               
                # به‌روزرسانی وضعیت فروش
                status = 'COMPLETED' if paid_amount >= total_amount else 'PENDING'
                update_query = "UPDATE sales SET payment_status = :status WHERE sale_id = :id"
                db.execute_update(update_query, (status, sale_id))
                # به‌روزرسانی بدهی تاجر
                merchant_query = """
                UPDATE merchants
                SET total_debt = total_debt - :amount
                WHERE merchant_id = (
                    SELECT merchant_id FROM sales WHERE sale_id = :sale_id
                )
                """
                db.execute_update(merchant_query, (amount, sale_id))
               
                messagebox.showinfo("موفقیت", f"دریافت {amount:,.0f} افغانی با موفقیت ثبت شد")
                dialog.destroy()
                self.load_merchant_sales()
               
            except ValueError:
                messagebox.showerror("خطا", "لطفاً مبلغ را به درستی وارد کنید")
                amount_entry.focus()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ثبت دریافت: {str(e)}")
       
        # دکمه‌ها
        tk.Button(
            button_frame,
            text="💾 ثبت دریافت",
            command=save_payment,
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
            text="❌ انصراف",
            command=dialog.destroy,
            bg=app_config.DANGER_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=10)
       
        amount_entry.focus()
        amount_entry.select_range(0, tk.END)
       
        dialog.bind('<Return>', lambda e: save_payment())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
               
           