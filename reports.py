# gui/modules/reports.py
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from datetime import datetime, timedelta
from database import db
from config import app_config


class ReportsModule(tk.Frame):
    """ماژول گزارش‌گیری"""
   
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
       
        self.setup_ui()
   
    def setup_ui(self):
        """ایجاد رابط کاربری"""
        # فریم اصلی
        main_frame = tk.Frame(self, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        # عنوان
        title_label = tk.Label(
            main_frame,
            text="گزارش‌گیری و آمار",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(anchor="w", pady=(0, 20))
       
        # فریم گزارش‌ها
        reports_frame = tk.LabelFrame(
            main_frame,
            text="📈 انواع گزارش‌ها",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR,
            bd=1,
            relief=tk.RAISED
        )
        reports_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
       
        # ایجاد کارت‌های گزارش
        self.create_report_cards(reports_frame)
   
    def create_report_cards(self, parent):
        """ایجاد کارت‌های گزارش"""
        # فریم کارت‌ها
        cards_frame = tk.Frame(parent, bg="white", padx=20, pady=20)
        cards_frame.pack(fill=tk.BOTH, expand=True)
       
        # لیست گزارش‌ها
        reports = [
            {
                "title": "📊 گزارش روزانه",
                "description": "گزارش خرید، فروش و سود روز",
                "color": "#2E86AB",
                "command": self.generate_daily_report
            },
            {
                "title": "💰 گزارش مالی",
                "description": "گزارش سود و زیان دوره‌ای",
                "color": "#28A745",
                "command": self.generate_financial_report
            },
            {
                "title": "🏦 گزارش سرمایه",
                "description": "گزارش تغییرات سرمایه و گردش مالی",
                "color": "#FFC107",
                "command": self.generate_capital_report
            },
            {
                "title": "📦 گزارش موجودی",
                "description": "گزارش کامل موجودی و ارزش آن",
                "color": "#17A2B8",
                "command": self.generate_inventory_report
            },
            {
                "title": "💸 گزارش مصارف",
                "description": "گزارش مصارف روزانه و دسته‌بندی شده",
                "color": "#DC3545",
                "command": self.generate_expenses_report
            },
            {
                "title": "👥 گزارش تجار",
                "description": "گزارش بدهی‌ها و فعالیت تجار",
                "color": "#6f42c1",
                "command": self.generate_merchants_report
            },
            {
                "title": "📤 گزارش فروش",
                "description": "گزارش فروش به تفکیک محصول و تاجر",
                "color": "#A23B72",
                "command": self.generate_sales_report
            },
            {
                "title": "📥 گزارش خرید",
                "description": "گزارش خرید به تفکیک فروشنده و محصول",
                "color": "#20c997",
                "command": self.generate_purchases_report
            },
        ]
       
        # ایجاد کارت‌ها در grid 2x4
        for i, report in enumerate(reports):
            row = i // 4
            col = i % 4
           
            card = self.create_report_card(cards_frame, report)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
       
        # تنظیم grid
        for i in range(2):  # 2 سطر
            cards_frame.grid_rowconfigure(i, weight=1)
        for i in range(4):  # 4 ستون
            cards_frame.grid_columnconfigure(i, weight=1)
   
    def create_report_card(self, parent, report_info):
        """ایجاد یک کارت گزارش"""
        card = tk.Frame(
            parent,
            bg="white",
            bd=1,
            relief=tk.RAISED,
            cursor="hand2"
        )
       
        # هدر کارت
        header = tk.Frame(card, bg=report_info["color"], height=40)
        header.pack(fill=tk.X)
       
        tk.Label(
            header,
            text=report_info["title"],
            font=(app_config.FONT_NAME, 12, "bold"),
            bg=report_info["color"],
            fg="white",
            padx=10,
            pady=5
        ).pack()
       
        # بدنه کارت
        body = tk.Frame(card, bg="white", padx=15, pady=15)
        body.pack(fill=tk.BOTH, expand=True)
       
        tk.Label(
            body,
            text=report_info["description"],
            font=(app_config.FONT_NAME, 10),
            bg="white",
            fg="#666",
            wraplength=150,
            justify="center"
        ).pack(pady=(0, 10))
       
        # دکمه تولید گزارش
        tk.Button(
            body,
            text="📄 تولید گزارش",
            command=report_info["command"],
            bg=report_info["color"],
            fg="white",
            font=(app_config.FONT_NAME, 10),
            relief=tk.FLAT,
            padx=20,
            pady=5,
            cursor="hand2"
        ).pack()
       
        # رویداد hover
        def on_enter(e):
            card.config(bg="#f0f0f0")
            body.config(bg="#f0f0f0")
       
        def on_leave(e):
            card.config(bg="white")
            body.config(bg="white")
       
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)
        header.bind("<Enter>", on_enter)
        header.bind("<Leave>", on_leave)
        body.bind("<Enter>", on_enter)
        body.bind("<Leave>", on_leave)
       
        return card
   
    def generate_daily_report(self):
        """تولید گزارش روزانه"""
        dialog = tk.Toplevel(self)
        dialog.title("گزارش روزانه")
        dialog.geometry("500x400")
        dialog.configure(bg="white")
        dialog.transient(self)
       
        # فریم اصلی
        main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
       
        # عنوان
        tk.Label(
            main_frame,
            text="گزارش روزانه",
            font=(app_config.FONT_NAME, 14, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        ).pack(pady=(0, 20))
       
        # انتخاب تاریخ
        tk.Label(
            main_frame,
            text="انتخاب تاریخ:",
            font=(app_config.FONT_NAME, 12),
            bg="white",
            anchor="w"
        ).pack(anchor="w", pady=(0, 5))
       
        date_frame = tk.Frame(main_frame, bg="white")
        date_frame.pack(fill=tk.X, pady=(0, 20))
       
        from datetime import datetime
        self.report_date_var = tk.StringVar(value=datetime.now().strftime("%Y/%m/%d"))
       
        date_entry = ttk.Entry(
            date_frame,
            textvariable=self.report_date_var,
            font=(app_config.FONT_NAME, 12),
            width=15
        )
        date_entry.pack(side=tk.LEFT, padx=(0, 10))
       
        # دکمه تولید
        tk.Button(
            date_frame,
            text="🧮 محاسبه گزارش",
            command=self.calculate_daily_report,
            bg=app_config.SUCCESS_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, 12),
            relief=tk.FLAT,
            padx=20,
            pady=5,
            cursor="hand2"
        ).pack(side=tk.LEFT)
       
        # فریم نتایج
        self.results_frame = tk.LabelFrame(
            main_frame,
            text="نتایج گزارش",
            font=(app_config.FONT_NAME, 12, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR,
            bd=1,
            relief=tk.RAISED
        )
        self.results_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
       
        # Text widget برای نمایش نتایج
        self.results_text = tk.Text(
            self.results_frame,
            wrap=tk.WORD,
            font=("Tahoma", 10),
            bg="white",
            fg="#333",
            padx=10,
            pady=10,
            height=10
        )
        self.results_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
       
        # دکمه بستن
        tk.Button(
            main_frame,
            text="❌ بستن",
            command=dialog.destroy,
            bg=app_config.DANGER_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, 12),
            relief=tk.FLAT,
            padx=30,
            pady=8,
            cursor="hand2"
        ).pack()
       
        # محاسبه گزارش برای امروز
        self.calculate_daily_report()
   
    def calculate_daily_report(self):
        """محاسبه گزارش روزانه"""
        try:
            date_str = self.report_date_var.get()
            report_date = datetime.strptime(date_str, "%Y/%m/%d")
           
            # پاک کردن متن قبلی
            self.results_text.delete("1.0", tk.END)
           
            # جمع خریدهای روز
            purchase_query = """
            SELECT COALESCE(SUM(total_amount), 0)
            FROM purchases
            WHERE TRUNC(purchase_date) = TRUNC(TO_DATE(:date, 'YYYY/MM/DD'))
            AND payment_method = 'نقدی'
            """
            total_purchases = db.execute_query(purchase_query, (date_str,))[0][0]
           
            # جمع فروش‌های روز
            sales_query = """
            SELECT COALESCE(SUM(total_amount), 0)
            FROM sales
            WHERE TRUNC(sale_date) = TRUNC(TO_DATE(:date, 'YYYY/MM/DD'))
            AND payment_method = 'نقدی'
            """
            total_sales = db.execute_query(sales_query, (date_str,))[0][0]
           
            # جمع مصارف روز
            expenses_query = """
            SELECT COALESCE(SUM(amount), 0)
            FROM daily_expenses
            WHERE TRUNC(expense_date) = TRUNC(TO_DATE(:date, 'YYYY/MM/DD'))
            """
            total_expenses = db.execute_query(expenses_query, (date_str,))[0][0]
           
            # جمع درآمدهای جانبی
            incomes_query = """
            SELECT COALESCE(SUM(amount), 0)
            FROM other_incomes
            WHERE TRUNC(income_date) = TRUNC(TO_DATE(:date, 'YYYY/MM/DD'))
            """
            total_incomes = db.execute_query(incomes_query, (date_str,))[0][0]
           
            # محاسبه سود/زیان
            profit_loss = total_sales - total_purchases - total_expenses + total_incomes
     # تولید گزارش
            report = f"""📊 گزارش روزانه - {date_str}
{'=' * 40}

📥 خریدهای نقدی: {total_purchases:,.0f} افغانی
📤 فروش‌های نقدی: {total_sales:,.0f} افغانی
💸 مصارف روز: {total_expenses:,.0f} افغانی
💰 درآمدهای جانبی: {total_incomes:,.0f} افغانی
{'─' * 40}
📈 سود/زیان خالص: {profit_loss:,.0f} افغانی

"""
           
            # وضعیت
            if profit_loss > 0:
                report += "✅ سودده\n"
            elif profit_loss < 0:
                report += "❌ ضررده\n"
            else:
                report += "⚖️ متوازن\n"
           
            # جزئیات خریدها
            purchase_detail_query = """
            SELECT p.product_name, pu.quantity_in_seer, pu.total_amount
            FROM purchases pu
            JOIN products p ON pu.product_id = p.product_id
            WHERE TRUNC(pu.purchase_date) = TRUNC(TO_DATE(:date, 'YYYY/MM/DD'))
            ORDER BY pu.total_amount DESC
            """
            purchase_details = db.execute_query(purchase_detail_query, (date_str,))
           
            if purchase_details:
                report += f"\n📥 جزئیات خریدها ({len(purchase_details)} مورد):\n"
                for product, quantity, amount in purchase_details:
                    report += f"  • {product}: {quantity:,.2f} سیر - {amount:,.0f} افغانی\n"
           
            # جزئیات فروش‌ها
            sales_detail_query = """
            SELECT p.product_name, s.quantity_seer, s.total_amount
            FROM sales s
            JOIN products p ON s.product_id = p.product_id
            WHERE TRUNC(s.sale_date) = TRUNC(TO_DATE(:date, 'YYYY/MM/DD'))
            ORDER BY s.total_amount DESC
            """
            sales_details = db.execute_query(sales_detail_query, (date_str,))
           
            if sales_details:
                report += f"\n📤 جزئیات فروش‌ها ({len(sales_details)} مورد):\n"
                for product, quantity, amount in sales_details:
                    report += f"  • {product}: {quantity:,.2f} سیر - {amount:,.0f} افغانی\n"
           
            self.results_text.insert("1.0", report)
           
        except Exception as e:
            self.results_text.insert("1.0", f"❌ خطا در محاسبه گزارش: {str(e)}")
   
    def generate_financial_report(self):
        """تولید گزارش مالی دوره‌ای"""
        self.show_date_range_report("گزارش مالی", self.calculate_financial_report)
   
    def generate_capital_report(self):
        """تولید گزارش سرمایه"""
        try:
            dialog = tk.Toplevel(self)
            dialog.title("گزارش سرمایه")
            dialog.geometry("600x500")
            dialog.configure(bg="white")
            dialog.transient(self)
           
            # فریم اصلی
            main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
            main_frame.pack(fill=tk.BOTH, expand=True)
           
            # عنوان
            tk.Label(
                main_frame,
                text="گزارش سرمایه",
                font=(app_config.FONT_NAME, 14, "bold"),
                bg="white",
                fg=app_config.PRIMARY_COLOR
            ).pack(pady=(0, 20))
           
            # دریافت آخرین سرمایه
            query = """
            SELECT initial_capital, current_capital, description, capital_date
            FROM capital
            WHERE capital_id = (SELECT MAX(capital_id) FROM capital)
            """
            result = db.execute_query(query)
           
            if not result:
                messagebox.showinfo("اطلاع", "اطلاعات سرمایه یافت نشد")
                dialog.destroy()
                return
           
            initial_capital, current_capital, description, capital_date = result[0]
           
            # Text widget برای نمایش گزارش
            text_frame = tk.Frame(main_frame, bg="white")
            text_frame.pack(fill=tk.BOTH, expand=True)
           
            text_widget = tk.Text(
                text_frame,
                wrap=tk.WORD,
                font=("Tahoma", 11),
                bg="white",
                fg="#333",
                padx=10,
                pady=10
            )
           
            # تولید گزارش
            report = f"""🏦 گزارش سرمایه
{'=' * 40}

📅 تاریخ گزارش: {datetime.now().strftime('%Y/%m/%d %H:%M')}
📅 تاریخ ثبت سرمایه: {capital_date.strftime('%Y/%m/%d') if capital_date else '-'}

💰 سرمایه اولیه: {initial_capital:,.0f} افغانی
💰 سرمایه فعلی: {current_capital:,.0f} افغانی
📈 تغییرات سرمایه: {(current_capital - initial_capital):,.0f} افغانی
📊 درصد تغییر: {((current_capital - initial_capital) / initial_capital * 100 if initial_capital != 0 else 0):.1f}%

📝 توضیحات: {description or 'بدون توضیح'}

{'─' * 40}
📊 جزئیات گردش مالی:
"""
           
            # خریدهای نقدی از زمان ثبت سرمایه
            purchases_query = """
            SELECT COALESCE(SUM(total_amount), 0)
            FROM purchases
            WHERE payment_method = 'نقدی'
            AND purchase_date >= :capital_date
            """
            total_purchases = db.execute_query(purchases_query, (capital_date,))[0][0]
           
            # فروش‌های نقدی
            sales_query = """
            SELECT COALESCE(SUM(total_amount), 0)
            FROM sales
            WHERE payment_method = 'نقدی'
            AND sale_date >= :capital_date
            """
            total_sales = db.execute_query(sales_query, (capital_date,))[0][0]
           
            # مصارف
            expenses_query = """
            SELECT COALESCE(SUM(amount), 0)
            FROM daily_expenses
            WHERE expense_date >= :capital_date
            """
            total_expenses = db.execute_query(expenses_query, (capital_date,))[0][0]
           
            # درآمدهای جانبی
            incomes_query = """
            SELECT COALESCE(SUM(amount), 0)
            FROM other_incomes
            WHERE income_date >= :capital_date
            """
            total_incomes = db.execute_query(incomes_query, (capital_date,))[0][0]
           
            report += f"""
📥 کل خریدهای نقدی: {total_purchases:,.0f} افغانی
📤 کل فروش‌های نقدی: {total_sales:,.0f} افغانی
💸 کل مصارف: {total_expenses:,.0f} افغانی
💰 کل درآمدهای جانبی: {total_incomes:,.0f} افغانی

📈 محاسبه مجدد سرمایه:
سرمایه اولیه: {initial_capital:,.0f}
+ فروش‌ها: {total_sales:,.0f}
- خریدها: {total_purchases:,.0f}
- مصارف: {total_expenses:,.0f}
+ درآمدهای جانبی: {total_incomes:,.0f}
{'─' * 40}
= سرمایه محاسبه شده: {initial_capital + total_sales - total_purchases - total_expenses + total_incomes:,.0f} افغانی
"""
           
            text_widget.insert("1.0", report)
            text_widget.config(state="disabled")
           
            # Scrollbar
            scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=text_widget.yview)
            text_widget.configure(yscrollcommand=scrollbar.set)
           
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
           
            # دکمه‌ها
            button_frame = tk.Frame(main_frame, bg="white")
            button_frame.pack(pady=(10, 0))
           
            def save_report():
                from tkinter import filedialog
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".txt",
                    filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                    title="ذخیره گزارش سرمایه"
                )
               
                if file_path:
                    try:
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(report)
                        messagebox.showinfo("موفقیت", f"گزارش در '{file_path}' ذخیره شد")
                    except Exception as e:
                        messagebox.showerror("خطا", f"خطا در ذخیره فایل: {str(e)}")
           
            tk.Button(
                button_frame,
                text="💾 ذخیره گزارش",
                command=save_report,
                bg=app_config.SUCCESS_COLOR,
                fg="white",
                font=(app_config.FONT_NAME, 12),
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
                font=(app_config.FONT_NAME, 12),
                relief=tk.FLAT,
                padx=20,
                pady=5,
                cursor="hand2"
            ).pack(side=tk.LEFT, padx=5)
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در تولید گزارش سرمایه: {str(e)}")
   
    def generate_inventory_report(self):
        """تولید گزارش موجودی"""
        # استفاده از ماژول موجودی
        from gui.modules.inventory import InventoryModule
        inventory_module = InventoryModule(self)
        inventory_module.generate_report()
   
    def generate_expenses_report(self):
        """تولید گزارش مصارف"""
        self.show_date_range_report("گزارش مصارف", self.calculate_expenses_report)
   
    def generate_merchants_report(self):
        """تولید گزارش تجار"""
        try:
            dialog = tk.Toplevel(self)
            dialog.title("گزارش تجار")
            dialog.geometry("700x500")
            dialog.configure(bg="white")
            dialog.transient(self)
           
            # فریم اصلی
            main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
            main_frame.pack(fill=tk.BOTH, expand=True)
           
            # عنوان
            tk.Label(
                main_frame,
                text="گزارش تجار و بدهی‌ها",
                font=(app_config.FONT_NAME, 14, "bold"),
                bg="white",
                fg=app_config.PRIMARY_COLOR
            ).pack(pady=(0, 20))
           
            # دریافت داده‌ها
            query = """
            SELECT
                m.merchant_id,
                m.merchant_name,
                m.phone_number,
                m.total_debt,
                COUNT(s.sale_id) as total_sales,
                SUM(CASE WHEN s.payment_status = 'PENDING' THEN 1 ELSE 0 END) as pending_sales,
                COALESCE(SUM(s.total_amount), 0) as total_sales_amount
            FROM merchants m
            LEFT JOIN sales s ON m.merchant_id = s.merchant_id
            WHERE m.status = 'ACTIVE'
            GROUP BY m.merchant_id, m.merchant_name, m.phone_number, m.total_debt
            ORDER BY m.total_debt DESC
            """
           
            result = db.execute_query(query)
           
            if not result:
                messagebox.showinfo("اطلاع", "اطلاعات تجار یافت نشد")
                dialog.destroy()
                return
           
            # Text widget برای نمایش گزارش
            text_frame = tk.Frame(main_frame, bg="white")
            text_frame.pack(fill=tk.BOTH, expand=True)
           
            text_widget = tk.Text(
                text_frame,
                wrap=tk.WORD,
                font=("Tahoma", 10),
                bg="white",
                fg="#333",
                padx=10,
                pady=10
            )
           
            # تولید گزارش
            report = f"""👥 گزارش تجار و بدهی‌ها
{'=' * 60}

📅 تاریخ گزارش: {datetime.now().strftime('%Y/%m/%d %H:%M')}
📊 تعداد تجار فعال: {len(result)}
💰 کل بدهی تجار: {sum(row[3] for row in result):,.0f} افغانی

{'─' * 60}
📋 لیست تجار:
"""
           
            for i, row in enumerate(result, 1):
                merchant_id, name, phone, debt, total_sales, pending_sales, total_amount = row
               
                status = "⚠️ بدهکار" if debt > 0 else "✅ بدون بدهی"
               
                report += f"""
{i}. {name} (ID: {merchant_id})
   📞 تلفن: {phone or '-'}
   💰 بدهی فعلی: {debt:,.0f} افغانی
   📊 تعداد فروش: {total_sales} (در انتظار: {pending_sales})
   📈 مجموع خریدها: {total_amount:,.0f} افغانی
   🏷️ وضعیت: {status}
"""
           
            text_widget.insert("1.0", report)
            text_widget.config(state="disabled")
           
            # Scrollbar
            scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=text_widget.yview)
            text_widget.configure(yscrollcommand=scrollbar.set)
           
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
           
            # دکمه‌ها
            button_frame = tk.Frame(main_frame, bg="white")
            button_frame.pack(pady=(10, 0))
           
            def save_report():
                from tkinter import filedialog
                file_path = filedialog.asksaveasfilename(
                    defaultextension=".txt",
                    filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                    title="ذخیره گزارش تجار"
                )
               
                if file_path:
                    try:
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(report)
                        messagebox.showinfo("موفقیت", f"گزارش در '{file_path}' ذخیره شد")
                    except Exception as e:
                        messagebox.showerror("خطا", f"خطا در ذخیره فایل: {str(e)}")
           
            tk.Button(
                button_frame,
                text="💾 ذخیره گزارش",
                command=save_report,
                bg=app_config.SUCCESS_COLOR,
                fg="white",
                font=(app_config.FONT_NAME, 12),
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
                font=(app_config.FONT_NAME, 12),
                relief=tk.FLAT,
                padx=20,
                pady=5,
                cursor="hand2"
            ).pack(side=tk.LEFT, padx=5)
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در تولید گزارش تجار: {str(e)}")
   
    def generate_sales_report(self):
        """تولید گزارش فروش"""
        self.show_date_range_report("گزارش فروش", self.calculate_sales_report)
   
    def generate_purchases_report(self):
        """تولید گزارش خرید"""
        self.show_date_range_report("گزارش خرید", self.calculate_purchases_report)
   
    def show_date_range_report(self, title, calculation_function):
        """نمایش دیالوگ انتخاب بازه تاریخ"""
        dialog = tk.Toplevel(self)
        dialog.title(title)
        dialog.geometry("500x600")
        dialog.configure(bg="white")
        dialog.transient(self)
       
        # فریم اصلی
        main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
       
        # عنوان
        tk.Label(
            main_frame,
            text=title,
            font=(app_config.FONT_NAME, 14, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        ).pack(pady=(0, 20))
       
        # انتخاب بازه تاریخ
        tk.Label(
            main_frame,
            text="بازه تاریخ:",
            font=(app_config.FONT_NAME, 12),
            bg="white",
            anchor="w"
        ).pack(anchor="w", pady=(0, 10))
       
        date_frame = tk.Frame(main_frame, bg="white")
        date_frame.pack(fill=tk.X, pady=(0, 20))
       
        # از تاریخ
        tk.Label(
            date_frame,
            text="از:",
            font=(app_config.FONT_NAME, 11),
            bg="white"
        ).pack(side=tk.LEFT, padx=(0, 5))
       
        self.from_date_var = tk.StringVar(value=(datetime.now() - timedelta(days=30)).strftime("%Y/%m/%d"))
        from_date_entry = ttk.Entry(
            date_frame,
            textvariable=self.from_date_var,
            font=(app_config.FONT_NAME, 11),
            width=12
        )
        from_date_entry.pack(side=tk.LEFT, padx=(0, 15))
       
        # تا تاریخ
        tk.Label(
            date_frame,
            text="تا:",
            font=(app_config.FONT_NAME, 11),
            bg="white"
        ).pack(side=tk.LEFT, padx=(0, 5))
       
        self.to_date_var = tk.StringVar(value=datetime.now().strftime("%Y/%m/%d"))
        to_date_entry = ttk.Entry(
            date_frame,
            textvariable=self.to_date_var,
            font=(app_config.FONT_NAME, 11),
            width=12
        )
        to_date_entry.pack(side=tk.LEFT)
       
        # دکمه تولید
        tk.Button(
            main_frame,
            text="🧮 محاسبه گزارش",
            command=lambda: calculation_function(dialog),
            bg=app_config.SUCCESS_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, 12),
            relief=tk.FLAT,
            padx=20,
            pady=5,
            cursor="hand2"
        ).pack(pady=(0, 20))
       
        # Text widget برای نمایش نتایج
        text_frame = tk.Frame(main_frame, bg="white")
        text_frame.pack(fill=tk.BOTH, expand=True)
       
        self.range_results_text = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=("Tahoma", 10),
            bg="white",
            fg="#333",
            padx=10,
            pady=10
        )
        self.range_results_text.pack(fill=tk.BOTH, expand=True)
       
        # Scrollbar
        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=self.range_results_text.yview)
        self.range_results_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
       
        # دکمه‌ها
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(pady=(10, 0))
       
        def save_report():
            report_text = self.range_results_text.get("1.0", tk.END)
            if not report_text.strip():
                messagebox.showwarning("هشدار", "گزارشی برای ذخیره وجود ندارد")
                return
           
            from tkinter import filedialog
            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title=f"ذخیره {title}"
            )
           
            if file_path:
                try:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(report_text)
                    messagebox.showinfo("موفقیت", f"گزارش در '{file_path}' ذخیره شد")
                except Exception as e:
                    messagebox.showerror("خطا", f"خطا در ذخیره فایل: {str(e)}")
       
        tk.Button(
            button_frame,
            text="💾 ذخیره گزارش",
            command=save_report,
            bg=app_config.INFO_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, 12),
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
            font=(app_config.FONT_NAME, 12),
            relief=tk.FLAT,
            padx=20,
            pady=5,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=5)
   
    def calculate_financial_report(self, dialog):
        """محاسبه گزارش مالی"""
        try:
            from_date = self.from_date_var.get()
            to_date = self.to_date_var.get()
           
            # پاک کردن متن قبلی
            self.range_results_text.delete("1.0", tk.END)
          
            # خریدها
            purchase_query = """
            SELECT COALESCE(SUM(total_amount), 0)
            FROM purchases
            WHERE purchase_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            AND payment_method = 'نقدی'
            """
            total_purchases = db.execute_query(purchase_query, (from_date, to_date))[0][0]
           
            # فروش‌ها
            sales_query = """
            SELECT COALESCE(SUM(total_amount), 0)
            FROM sales
            WHERE sale_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            AND payment_method = 'نقدی'
            """
            total_sales = db.execute_query(sales_query, (from_date, to_date))[0][0]
           
            # مصارف
            expenses_query = """
            SELECT COALESCE(SUM(amount), 0)
            FROM daily_expenses
            WHERE expense_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            """
            total_expenses = db.execute_query(expenses_query, (from_date, to_date))[0][0]
           
            # درآمدهای جانبی
            incomes_query = """
            SELECT COALESCE(SUM(amount), 0)
            FROM other_incomes
            WHERE income_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            """
            total_incomes = db.execute_query(incomes_query, (from_date, to_date))[0][0]
           
            # محاسبه سود
            profit_loss = total_sales - total_purchases - total_expenses + total_incomes
           
            # تولید گزارش
            report = f"""💰 گزارش مالی
{'=' * 50}

📅 بازه تاریخ: از {from_date} تا {to_date}

📥 خریدهای نقدی: {total_purchases:,.0f} افغانی
📤 فروش‌های نقدی: {total_sales:,.0f} افغانی
💸 مصارف: {total_expenses:,.0f} افغانی
💰 درآمدهای جانبی: {total_incomes:,.0f} افغانی
{'─' * 50}
📈 سود/زیان خالص: {profit_loss:,.0f} افغانی

📊 درصد سود نسبت به فروش: {(profit_loss / total_sales * 100 if total_sales > 0 else 0):.1f}%
📊 درصد سود نسبت به خرید: {(profit_loss / total_purchases * 100 if total_purchases > 0 else 0):.1f}%

"""
           
            # وضعیت
            if profit_loss > 0:
                report += "✅ سودده\n"
            elif profit_loss < 0:
                report += "❌ ضررده\n"
            else:
                report += "⚖️ متوازن\n"
           
            self.range_results_text.insert("1.0", report)
           
        except Exception as e:
            self.range_results_text.insert("1.0", f"❌ خطا در محاسبه گزارش: {str(e)}")
   
    def calculate_expenses_report(self, dialog):
        """محاسبه گزارش مصارف"""
        try:
            from_date = self.from_date_var.get()
            to_date = self.to_date_var.get()
           
            # پاک کردن متن قبلی
            self.range_results_text.delete("1.0", tk.END)
           
            # دریافت مصارف
            query = """
            SELECT expense_type, SUM(amount), COUNT(*)
            FROM daily_expenses
            WHERE expense_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            GROUP BY expense_type
            ORDER BY SUM(amount) DESC
            """
            result = db.execute_query(query, (from_date, to_date))
           
            if not result:
                self.range_results_text.insert("1.0", f"❌ هیچ مصرفی در بازه {from_date} تا {to_date} یافت نشد")
                return
           
            total_expenses = sum(row[1] for row in result)
           
            # تولید گزارش
            report = f"""💸 گزارش مصارف
{'=' * 50}

📅 بازه تاریخ: از {from_date} تا {to_date}
💰 کل مصارف: {total_expenses:,.0f} افغانی
📊 تعداد رکوردها: {sum(row[2] for row in result)}

{'─' * 50}
📋 دسته‌بندی مصارف:
"""
           
            for expense_type, amount, count in result:
                percentage = (amount / total_expenses * 100) if total_expenses > 0 else 0
                report += f"\n🏷️ {expense_type}:\n"
                report += f"   • تعداد: {count} مورد\n"
                report += f"   • مبلغ: {amount:,.0f} افغانی\n"
                report += f"   • درصد: {percentage:.1f}%\n"
                report += f"   {'─' * 30}"
           
            # جزئیات روزانه
            daily_query = """
            SELECT TRUNC(expense_date), expense_type, amount, description
            FROM daily_expenses
            WHERE expense_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            ORDER BY expense_date DESC
            """
            daily_result = db.execute_query(daily_query, (from_date, to_date))
           
            if daily_result:
                report += f"\n\n📅 جزئیات روزانه:\n"
                current_date = None
                day_total = 0
               
                for row in daily_result:
                    date, expense_type, amount, description = row
                    date_str = date.strftime('%Y/%m/%d') if date else '-'
                   
                    if date_str != current_date:
                        if current_date:
                            report += f"   └ کل روز: {day_total:,.0f} افغانی\n\n"
                        current_date = date_str
                        day_total = 0
                        report += f"\n📅 {date_str}:\n"
                   
                    day_total += amount
                    desc = f" - {description}" if description else ""
                    report += f"   • {expense_type}: {amount:,.0f} افغانی{desc}\n"
               
                if current_date:
                    report += f"   └ کل روز: {day_total:,.0f} افغانی\n"
           
            self.range_results_text.insert("1.0", report)
           
        except Exception as e:
            self.range_results_text.insert("1.0", f"❌ خطا در محاسبه گزارش: {str(e)}")
   
    def calculate_sales_report(self, dialog):
        """محاسبه گزارش فروش"""
        try:
            from_date = self.from_date_var.get()
            to_date = self.to_date_var.get()
           
            # پاک کردن متن قبلی
            self.range_results_text.delete("1.0", tk.END)
           
            # آمار کلی
            stats_query = """
            SELECT
                COUNT(*) as total_sales,
                SUM(quantity_seer) as total_quantity,
                SUM(total_amount) as total_amount,
                AVG(price_per_seer) as avg_price,
                SUM(CASE WHEN payment_method = 'نقدی' THEN total_amount ELSE 0 END) as cash_amount,
                SUM(CASE WHEN payment_method = 'قرض' THEN total_amount ELSE 0 END) as credit_amount
            FROM sales
            WHERE sale_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            """
            stats = db.execute_query(stats_query, (from_date, to_date))[0]
           
            total_sales, total_quantity, total_amount, avg_price, cash_amount, credit_amount = stats
           
            if not total_sales:
                self.range_results_text.insert("1.0", f"❌ هیچ فروشی در بازه {from_date} تا {to_date} یافت نشد")
                return
           
            # تولید گزارش
            report = f"""📤 گزارش فروش
{'=' * 50}

📅 بازه تاریخ: از {from_date} تا {to_date}

📊 آمار کلی:
• تعداد فروش: {total_sales:,} مورد
• کل مقدار: {total_quantity or 0:,.2f} سیر
• کل مبلغ: {total_amount or 0:,.0f} افغانی
• متوسط قیمت هر سیر: {avg_price or 0:,.0f} افغانی
• فروش نقدی: {cash_amount or 0:,.0f} افغانی
• فروش قرضی: {credit_amount or 0:,.0f} افغانی

{'─' * 50}
📈 فروش به تفکیک محصول:
"""
           
            # فروش به تفکیک محصول
            product_query = """
            SELECT
                p.product_name,
                COUNT(s.sale_id) as sales_count,
                SUM(s.quantity_seer) as total_quantity,
                SUM(s.total_amount) as total_amount
            FROM sales s
            JOIN products p ON s.product_id = p.product_id
            WHERE s.sale_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            GROUP BY p.product_name
            ORDER BY SUM(s.total_amount) DESC
            """
            product_result = db.execute_query(product_query, (from_date, to_date))
           
            for product, count, quantity, amount in product_result:
                percentage = (amount / total_amount * 100) if total_amount > 0 else 0
                report += f"\n🏷️ {product}:\n"
                report += f"   • تعداد فروش: {count} مورد\n"
                report += f"   • کل مقدار: {quantity or 0:,.2f} سیر\n"
                report += f"   • کل مبلغ: {amount or 0:,.0f} افغانی\n"
                report += f"   • سهم از کل: {percentage:.1f}%\n"
                report += f"   {'─' * 30}"
           
            # فروش به تفکیک تاجر
            merchant_query = """
            SELECT
                m.merchant_name,
                COUNT(s.sale_id) as sales_count,
                SUM(s.quantity_seer) as total_quantity,
                SUM(s.total_amount) as total_amount
            FROM sales s
            JOIN merchants m ON s.merchant_id = m.merchant_id
            WHERE s.sale_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            GROUP BY m.merchant_name
            ORDER BY SUM(s.total_amount) DESC
            LIMIT 10
            """
            merchant_result = db.execute_query(merchant_query, (from_date, to_date))
           
            if merchant_result:
                report += f"\n\n👥 ۱۰ تاجر برتر:\n"
                for i, (merchant, count, quantity, amount) in enumerate(merchant_result, 1):
                    report += f"\n{i}. {merchant}:\n"
                    report += f"   • تعداد خرید: {count} مورد\n"
                    report += f"   • کل مقدار: {quantity or 0:,.2f} سیر\n"
                    report += f"   • کل مبلغ: {amount or 0:,.0f} افغانی\n"
                    report += f"   {'─' * 30}"
           
            self.range_results_text.insert("1.0", report)
           
        except Exception as e:
            self.range_results_text.insert("1.0", f"❌ خطا در محاسبه گزارش: {str(e)}")
   
    def calculate_purchases_report(self, dialog):
        """محاسبه گزارش خرید"""
        try:
            from_date = self.from_date_var.get()
            to_date = self.to_date_var.get()
           
            # پاک کردن متن قبلی
            self.range_results_text.delete("1.0", tk.END)
           
            # آمار کلی
            stats_query = """
            SELECT
                COUNT(*) as total_purchases,
                SUM(quantity_in_seer) as total_quantity,
                SUM(total_amount) as total_amount,
                AVG(price_per_seer) as avg_price,
                SUM(CASE WHEN payment_method = 'نقدی' THEN total_amount ELSE 0 END) as cash_amount,
                SUM(CASE WHEN payment_method = 'قرض' THEN total_amount ELSE 0 END) as credit_amount
            FROM purchases
            WHERE purchase_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            """
            stats = db.execute_query(stats_query, (from_date, to_date))[0]
           
            total_purchases, total_quantity, total_amount, avg_price, cash_amount, credit_amount = stats
           
            if not total_purchases:
                self.range_results_text.insert("1.0", f"❌ هیچ خریدی در بازه {from_date} تا {to_date} یافت نشد")
                return
           
            # تولید گزارش
            report = f"""📥 گزارش خرید
{'=' * 50}

📅 بازه تاریخ: از {from_date} تا {to_date}

📊 آمار کلی:
• تعداد خرید: {total_purchases:,} مورد
• کل مقدار: {total_quantity or 0:,.2f} سیر
• کل مبلغ: {total_amount or 0:,.0f} افغانی
• متوسط قیمت هر سیر: {avg_price or 0:,.0f} افغانی
• خرید نقدی: {cash_amount or 0:,.0f} افغانی
• خرید قرضی: {credit_amount or 0:,.0f} افغانی

{'─' * 50}
📈 خرید به تفکیک محصول:
"""
           
            # خرید به تفکیک محصول
            product_query = """
            SELECT
                p.product_name,
                COUNT(pu.purchase_id) as purchases_count,
                SUM(pu.quantity_in_seer) as total_quantity,
                SUM(pu.total_amount) as total_amount
            FROM purchases pu
            JOIN products p ON pu.product_id = p.product_id
            WHERE pu.purchase_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            GROUP BY p.product_name
            ORDER BY SUM(pu.total_amount) DESC
            """
            product_result = db.execute_query(product_query, (from_date, to_date))
           
            for product, count, quantity, amount in product_result:
                percentage = (amount / total_amount * 100) if total_amount > 0 else 0
                report += f"\n🏷️ {product}:\n"
                report += f"   • تعداد خرید: {count} مورد\n"
                report += f"   • کل مقدار: {quantity or 0:,.2f} سیر\n"
                report += f"   • کل مبلغ: {amount or 0:,.0f} افغانی\n"
                report += f"   • سهم از کل: {percentage:.1f}%\n"
                report += f"   {'─' * 30}"
           
            # خرید به تفکیک فروشنده
            supplier_query = """
            SELECT
                s.supplier_name,
                COUNT(pu.purchase_id) as purchases_count,
                SUM(pu.quantity_in_seer) as total_quantity,
                SUM(pu.total_amount) as total_amount
            FROM purchases pu
            JOIN suppliers s ON pu.supplier_id = s.supplier_id
            WHERE pu.purchase_date BETWEEN TO_DATE(:from_date, 'YYYY/MM/DD')
            AND TO_DATE(:to_date, 'YYYY/MM/DD')
            GROUP BY s.supplier_name
            ORDER BY SUM(pu.total_amount) DESC
            LIMIT 10
            """
            supplier_result = db.execute_query(supplier_query, (from_date, to_date))
           
            if supplier_result:
                report += f"\n\n👥 ۱۰ فروشنده برتر:\n"
                for i, (supplier, count, quantity, amount) in enumerate(supplier_result, 1):
                    report += f"\n{i}. {supplier}:\n"
                    report += f"   • تعداد فروش: {count} مورد\n"
                    report += f"   • کل مقدار: {quantity or 0:,.2f} سیر\n"
                    report += f"   • کل مبلغ: {amount or 0:,.0f} افغانی\n"
                    report += f"   {'─' * 30}"
           
            self.range_results_text.insert("1.0", report)
           
        except Exception as e:
            self.range_results_text.insert("1.0", f"❌ خطا در محاسبه گزارش: {str(e)}")
