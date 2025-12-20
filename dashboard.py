# gui/dashboard.py
import tkinter as tk
from tkinter import ttk
from database import db
from config import app_config
from datetime import datetime, timedelta


class Dashboard(tk.Frame):
    """داشبورد مدیریت"""
   
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
       
        self.setup_ui()
        self.load_stats()
   
    def setup_ui(self):
        """ایجاد رابط کاربری داشبورد"""
        # فریم اصلی با scrollbar
        main_frame = tk.Frame(self, bg="white")
        main_frame.pack(fill=tk.BOTH, expand=True)
       
        # کانوا برای scroll
        canvas = tk.Canvas(main_frame, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg="white")
       
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
       
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
       
        # بسته‌بندی
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
       
        # عنوان
        title_label = tk.Label(
            self.scrollable_frame,
            text="داشبورد مدیریت آلو",
            font=(app_config.FONT_NAME, 16, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(20, 10))
       
        # تاریخ امروز
        today = datetime.now().strftime("%Y/%m/%d")
        date_label = tk.Label(
            self.scrollable_frame,
            text=f"📅 تاریخ امروز: {today}",
            font=(app_config.FONT_NAME, 12),
            bg="white",
            fg="#666"
        )
        date_label.pack(pady=(0, 20))
       
        # کارت‌های آماری
        self.create_stat_cards()
       
        # نمودارها و گزارشات
        self.create_charts()
       
        # هشدارها و اعلان‌ها
        self.create_alerts()
   
    def create_stat_cards(self):
        """ایجاد کارت‌های آماری"""
        # فریم کارت‌ها
        cards_frame = tk.Frame(self.scrollable_frame, bg="white")
        cards_frame.pack(fill=tk.X, padx=20, pady=10)
       
        # کارت‌های آماری
        stats = [
            {
                "title": "فروشندگان فعال",
                "query": "SELECT COUNT(*) FROM suppliers WHERE status = 'ACTIVE'",
                "color": "#2E86AB",
                "icon": "👥"
            },
            {
                "title": "تجار فعال",
                "query": "SELECT COUNT(*) FROM merchants WHERE status = 'ACTIVE'",
                "color": "#A23B72",
                "icon": "🛒"
            },
            {
                "title": "محصولات فعال",
                "query": "SELECT COUNT(*) FROM products WHERE is_active = 'Y'",
                "color": "#28A745",
                "icon": "📦"
            },
            {
                "title": "موجودی کل (سیر)",
                "query": "SELECT COALESCE(SUM(quantity_seer), 0) FROM inventory",
                "color": "#FFC107",
                "icon": "📊"
            },
            {
                "title": "کل بدهی تجار",
                "query": "SELECT COALESCE(SUM(total_debt), 0) FROM merchants",
                "color": "#DC3545",
                "icon": "💰"
            },
            {
                "title": "سرمایه فعلی",
                "query": "SELECT current_capital FROM capital WHERE capital_id = (SELECT MAX(capital_id) FROM capital)",
                "color": "#17A2B8",
                "icon": "🏦"
            }
        ]
       
        # ایجاد کارت‌ها
        self.stat_labels = {}
        for i, stat in enumerate(stats):
            row = i // 3
            col = i % 3
           
            card = tk.Frame(
                cards_frame,
                bg=stat["color"],
                bd=0,
                relief=tk.RAISED,
                width=200,
                height=120
            )
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            card.grid_propagate(False)
           
            # محتوای کارت
            content_frame = tk.Frame(card, bg="white")
            content_frame.place(relx=0, rely=0, relwidth=1, relheight=1)
           
            # آیکون و عنوان
            tk.Label(
                content_frame,
                text=stat["icon"],
                font=(app_config.FONT_NAME, 24),
                bg="white",
                fg=stat["color"]
            ).pack(pady=(10, 5))
           
            tk.Label(
                content_frame,
                text=stat["title"],
                font=(app_config.FONT_NAME, 10),
                bg="white",
                fg="#666"
            ).pack()
           
            # مقدار
            value_label = tk.Label(
                content_frame,
                text="در حال بارگذاری...",
                font=(app_config.FONT_NAME, 14, "bold"),
                bg="white",
                fg=stat["color"]
            )
            value_label.pack(pady=5)
           
            self.stat_labels[stat["title"]] = (value_label, stat["query"])
       
        # تنظیم grid
        cards_frame.grid_columnconfigure(0, weight=1)
        cards_frame.grid_columnconfigure(1, weight=1)
        cards_frame.grid_columnconfigure(2, weight=1)
   
    def create_charts(self):
        """ایجاد نمودارها"""
        # فریم نمودارها
        charts_frame = tk.LabelFrame(
            self.scrollable_frame,
            text="📈 نمودارهای آماری",
            font=(app_config.FONT_NAME, 12, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR,
            bd=1,
            relief=tk.RAISED
        )
        charts_frame.pack(fill=tk.X, padx=20, pady=20, ipady=10)
       
        # نمودار فروش روزانه
        sales_frame = tk.Frame(charts_frame, bg="white")
        sales_frame.pack(fill=tk.X, padx=10, pady=10)
       
        tk.Label(
            sales_frame,
            text="فروش ۷ روز اخیر:",
            font=(app_config.FONT_NAME, 11),
            bg="white",
            anchor="w"
        ).pack(anchor="w")
       
        self.sales_chart = tk.Frame(sales_frame, bg="#f8f9fa", height=150)
        self.sales_chart.pack(fill=tk.X, pady=(5, 0))
       
        # نمودار موجودی
        inventory_frame = tk.Frame(charts_frame, bg="white")
        inventory_frame.pack(fill=tk.X, padx=10, pady=10)
       
        tk.Label(
            inventory_frame,
            text="موجودی محصولات:",
            font=(app_config.FONT_NAME, 11),
            bg="white",
            anchor="w"
        ).pack(anchor="w")
       
        self.inventory_chart = tk.Frame(inventory_frame, bg="#f8f9fa", height=150)
        self.inventory_chart.pack(fill=tk.X, pady=(5, 0))
   
    def create_alerts(self):
        """ایجاد بخش هشدارها"""
        # فریم هشدارها
        alerts_frame = tk.LabelFrame(
            self.scrollable_frame,
            text="⚠️ هشدارها و اعلان‌ها",
            font=(app_config.FONT_NAME, 12, "bold"),
            bg="white",
            fg="#DC3545",
            bd=1,
            relief=tk.RAISED
        )
        alerts_frame.pack(fill=tk.X, padx=20, pady=(0, 20), ipady=10)
       
        # لیست هشدارها
        self.alerts_listbox = tk.Listbox(
            alerts_frame,
            bg="white",
            font=(app_config.FONT_NAME, 10),
            height=6,
            bd=0,
            highlightthickness=0
        )
        self.alerts_listbox.pack(fill=tk.X, padx=10, pady=10)
       
        # scrollbar برای لیست هشدارها
        scrollbar = ttk.Scrollbar(self.alerts_listbox)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.alerts_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.alerts_listbox.yview)
   
    def load_stats(self):
        """بارگذاری آمار و اطلاعات"""
        try:
            # بارگذاری کارت‌های آماری
            for title, (label, query) in self.stat_labels.items():
                try:
                    result = db.execute_query(query)
                    if result:
                        value = result[0][0]
                        # فرمت کردن اعداد
                        if isinstance(value, (int, float)):
                            if value >= 1000:
                                value = f"{value:,.0f}"
                            else:
                                value = str(value)
                       
                        label.config(text=value)
                except Exception as e:
                    label.config(text="خطا")
           
            # بارگذاری هشدارها
            self.load_alerts()
           
            # بارگذاری نمودارها بعد از 1 ثانیه
            self.after(1000, self.load_charts)
           
        except Exception as e:
            print(f"خطا در بارگذاری آمار: {str(e)}")
   
    def load_alerts(self):
        """بارگذاری هشدارها"""
        try:
            # پاک کردن لیست قبلی
            self.alerts_listbox.delete(0, tk.END)
           
            alerts = []
           
            # بررسی موجودی کم
            query = """
            SELECT p.product_name, i.quantity_seer
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            WHERE i.quantity_seer < 50
            ORDER BY i.quantity_seer
            """
            result = db.execute_query(query)
            for row in result:
                alerts.append(f"⚠️ موجودی کم: {row[0]} ({row[1]} سیر)")
           
            # بررسی بدهی‌های بالا
            query = """
            SELECT merchant_name, total_debt
            FROM merchants
            WHERE total_debt > 5000
            ORDER BY total_debt DESC
            """
            result = db.execute_query(query)
            for row in result:
                alerts.append(f"💰 بدهی بالا: {row[0]} ({row[1]:,.0f} افغانی)")
           
            # بررسی پرداخت‌های معوق
            query = """
            SELECT COUNT(*)
            FROM purchases
            WHERE payment_method = 'قرض'
            AND payment_status = 'PENDING'
            """
            result = db.execute_query(query)
            pending_purchases = result[0][0]
            if pending_purchases > 0:
                alerts.append(f"📝 خریدهای معوق: {pending_purchases} مورد")
           
            # اگر هشداری نبود
            if not alerts:
                alerts.append("✅ هیچ هشداری وجود ندارد")
           
            # افزودن به لیست
            for alert in alerts:
                self.alerts_listbox.insert(tk.END, alert)
           
        except Exception as e:
            self.alerts_listbox.insert(0, f"❌ خطا در بارگذاری هشدارها: {str(e)}")
   
    def load_charts(self):
        """بارگذاری نمودارها"""
        try:
            # نمودار فروش ۷ روز اخیر
            end_date = datetime.now()
            start_date = end_date - timedelta(days=6)
           
            query = """
            SELECT TRUNC(sale_date) as day, SUM(total_amount) as total
            FROM sales
            WHERE sale_date >= :start_date
            GROUP BY TRUNC(sale_date)
            ORDER BY day
            """
           
            result = db.execute_query(query, (start_date,))
           
            if result:
                # ایجاد نمودار ساده
                self.draw_simple_chart(self.sales_chart, result, "فروش روزانه")
           
            # نمودار موجودی
            query = """
            SELECT p.product_name, i.quantity_seer
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            ORDER BY i.quantity_seer DESC
            """
           
            result = db.execute_query(query)
           
            if result:
                self.draw_simple_chart(self.inventory_chart, result[:5], "موجودی محصولات")
           
        except Exception as e:
            print(f"خطا در بارگذاری نمودارها: {str(e)}")
   
    def draw_simple_chart(self, parent, data, title):
        """رسم نمودار ساده"""
        try:
            # پاک کردن محتوای قبلی
            for widget in parent.winfo_children():
                widget.destroy()
           
            if not data:
                tk.Label(
                    parent,
                    text="داده‌ای برای نمایش وجود ندارد",
                    bg="#f8f9fa",
                    fg="#666"
                ).pack(expand=True)
                return
           
            # پیدا کردن بیشترین مقدار
            max_value = max(row[1] for row in data)
            if max_value <= 0:
                max_value = 1
           
            # ایجاد نمودار
            canvas_width = parent.winfo_width() or 500
            canvas_height = parent.winfo_height() or 150
           
            canvas = tk.Canvas(
                parent,
                bg="#f8f9fa",
                highlightthickness=0,
                width=canvas_width,
                height=canvas_height
            )
            canvas.pack(fill=tk.BOTH, expand=True)
           
            # محاسبه عرض هر ستون
            bar_count = len(data)
            bar_width = (canvas_width - 100) / bar_count
            x_margin = 50
           
            # رسم ستون‌ها
            for i, (label, value) in enumerate(data):
                x1 = x_margin + i * bar_width
                x2 = x1 + bar_width * 0.8
               
                # ارتفاع ستون
                bar_height = (value / max_value) * (canvas_height - 80)
                y1 = canvas_height - 30 - bar_height
                y2 = canvas_height - 30
               
                # رسم ستون
                color = app_config.PRIMARY_COLOR if i % 2 == 0 else app_config.SECONDARY_COLOR
                canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="white")
               
                # مقدار
                if isinstance(value, (int, float)):
                    text = f"{value:,.0f}"
                else:
                    text = str(value)
               
                canvas.create_text(
                    (x1 + x2) / 2,
                    y1 - 10,
                    text=text,
                    font=(app_config.FONT_NAME, 8),
                    fill="#333"
                )
               
                # برچسب
                if isinstance(label, datetime):
                    label_text = label.strftime("%m/%d")
                else:
                    label_text = str(label)[:10]
               
                canvas.create_text(
                    (x1 + x2) / 2,
                    y2 + 15,
                    text=label_text,
                    font=(app_config.FONT_NAME, 8),
                    fill="#666"
                )
           
            # عنوان
            canvas.create_text(
                canvas_width / 2,
                20,
                text=title,
                font=(app_config.FONT_NAME, 10, "bold"),
                fill="#333"
            )
           
        except Exception as e:
            print(f"خطا در رسم نمودار: {str(e)}")