# gui/modules/inventory.py
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from database import db
from config import app_config


class InventoryModule(tk.Frame):
    """ماژول مدیریت موجودی"""
   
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
            text="مدیریت موجودی انبار",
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
       
        # فیلتر موجودی کم
        self.low_stock_var = tk.BooleanVar()
        low_stock_check = tk.Checkbutton(
            search_frame,
            text="نمایش فقط موجودی کم (کمتر از 50 سیر)",
            variable=self.low_stock_var,
            command=self.on_filter,
            bg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            cursor="hand2"
        )
        low_stock_check.pack(side=tk.LEFT, padx=(20, 0))
       
        # دکمه‌های عملیاتی
        button_frame = tk.Frame(top_frame, bg="white")
        button_frame.pack(side=tk.RIGHT)
       
        buttons = [
            ("✏️ ویرایش موجودی", self.edit_inventory, app_config.WARNING_COLOR),
            ("🔄 بروزرسانی", self.load_data, app_config.INFO_COLOR),
            ("📊 گزارش موجودی", self.generate_report, "#6f42c1"),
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
            text="تعداد محصولات: 0 | کل موجودی: 0 سیر | ارزش کل: 0 افغانی",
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
        columns = ('ID', 'نام محصول', 'نوع', 'موجودی (سیر)', 'قیمت خرید', 'ارزش موجودی', 'آخرین بروزرسانی')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            height=15,
            selectmode='browse'
        )
       
        # تنظیم ستون‌ها
        column_widths = [50, 150, 100, 100, 80, 100, 120]
        for col, width in zip(columns, column_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor='center')
       
        # رنگ‌آمیزی ردیف‌ها بر اساس موجودی
        self.tree.tag_configure('low', background='#ffe6e6')  # قرمز کم رنگ برای موجودی کم
        self.tree.tag_configure('normal', background='white')
       
        # افزودن scrollbar
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
       
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(xscrollcommand=hsb.set)
        hsb.pack(side=tk.BOTTOM, fill=tk.X)
       
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
       
        # رویداد double-click
        self.tree.bind('<Double-1>', lambda e: self.edit_inventory())
   
    def load_data(self):
        """بارگذاری داده‌ها از دیتابیس"""
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # دریافت داده‌ها
            query = """
            SELECT
                i.inventory_id,
                p.product_id,
                p.product_name,
                pt.type_name,
                i.quantity_seer,
                p.current_buy_price,
                (i.quantity_seer * p.current_buy_price) as inventory_value,
                i.last_updated
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            JOIN product_types pt ON p.product_type_id = pt.product_type_id
            WHERE p.is_active = 'Y'
            ORDER BY i.quantity_seer
            """
           
            result = db.execute_query(query)
           
            if not result:
                self.info_label.config(text="تعداد محصولات: 0 | کل موجودی: 0 سیر | ارزش کل: 0 افغانی")
                return
           
            total_quantity = 0
            total_value = 0
           
            for row in result:
                quantity = row[4] if row[4] else 0
                value = row[6] if row[6] else 0
               
                total_quantity += quantity
                total_value += value
               
                # انتخاب تگ بر اساس موجودی
                tag = 'low' if quantity < 50 else 'normal'
               
                values = (
                    int(row[1]),  # product_id
                    row[2],       # product_name
                    row[3],       # type_name
                    f"{quantity:,.2f}",
                    f"{row[5]:,.0f}" if row[5] else '-',
                    f"{value:,.0f}" if value else '-',
                    row[7].strftime('%Y/%m/%d %H:%M') if row[7] else '-'
                )
                self.tree.insert('', tk.END, values=values, tags=(tag,))
           
            # به‌روزرسانی اطلاعات
            self.info_label.config(
                text=f"تعداد محصولات: {len(result)} | "
                     f"کل موجودی: {total_quantity:,.2f} سیر | "
                     f"ارزش کل: {total_value:,.0f} افغانی"
            )
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")
   
    def on_search(self, event=None):
        """جستجوی داده‌ها"""
        search_text = self.search_var.get().strip()
        low_stock = self.low_stock_var.get()
       
        try:
            # پاک کردن داده‌های قبلی
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # ایجاد کوئری جستجو
            base_query = """
            SELECT
                i.inventory_id,
                p.product_id,
                p.product_name,
                pt.type_name,
                i.quantity_seer,
                p.current_buy_price,
                (i.quantity_seer * p.current_buy_price) as inventory_value,
                i.last_updated
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            JOIN product_types pt ON p.product_type_id = pt.product_type_id
            WHERE p.is_active = 'Y'
            """
           
            params = []
           
            if search_text:
                base_query += """
                AND (UPPER(p.product_name) LIKE UPPER(:search)
                     OR UPPER(pt.type_name) LIKE UPPER(:search))
                """
                params.append(f'%{search_text}%')
           
            if low_stock:
                base_query += " AND i.quantity_seer < 50"
           
            base_query += " ORDER BY i.quantity_seer"
           
            result = db.execute_query(base_query, tuple(params) if params else None)
           
            if not result:
                self.info_label.config(text="هیچ نتیجه‌ای یافت نشد")
                return
           
            total_quantity = 0
            total_value = 0
           
            for row in result:
                quantity = row[4] if row[4] else 0
                value = row[6] if row[6] else 0
               
                total_quantity += quantity
                total_value += value
               
                tag = 'low' if quantity < 50 else 'normal'
               
                values = (
                    int(row[1]),
                    row[2],
                    row[3],
                    f"{quantity:,.2f}",
                    f"{row[5]:,.0f}" if row[5] else '-',
                    f"{value:,.0f}" if value else '-',
                    row[7].strftime('%Y/%m/%d %H:%M') if row[7] else '-'
                )
                self.tree.insert('', tk.END, values=values, tags=(tag,))
           
            self.info_label.config(
                text=f"تعداد نتایج: {len(result)} | "
                     f"کل موجودی: {total_quantity:,.2f} سیر | "
                     f"ارزش کل: {total_value:,.0f} افغانی"
            )
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در جستجو: {str(e)}")
   
    def on_filter(self):
        """اعمال فیلتر موجودی کم"""
        self.on_search()
   
    def edit_inventory(self):
        """ویرایش موجودی محصول انتخاب شده"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("هشدار", "لطفاً یک محصول را انتخاب کنید")
            return
       
        item = self.tree.item(selected_item[0])
        product_id = item['values'][0]
        product_name = item['values'][1]
        current_quantity = float(item['values'][3].replace(',', ''))
       
        self.show_edit_dialog(product_id, product_name, current_quantity)
   
    def show_edit_dialog(self, product_id, product_name, current_quantity):
        """نمایش دیالوگ ویرایش موجودی"""
        dialog = tk.Toplevel(self)
        dialog.title(f"ویرایش موجودی - {product_name}")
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
            text="ویرایش موجودی انبار",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(0, 20))
       
        # اطلاعات محصول
        info_frame = tk.Frame(main_frame, bg="#f8f9fa", bd=1, relief=tk.SUNKEN, padx=10, pady=10)
        info_frame.pack(fill=tk.X, pady=(0, 20))
       
        tk.Label(
            info_frame,
            text=f"محصول: {product_name}",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL, "bold"),
            bg="#f8f9fa",
            anchor="w"
        ).pack(anchor="w")
       
        tk.Label(
            info_frame,
            text=f"موجودی فعلی: {current_quantity:,.2f} سیر",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="#f8f9fa",
            anchor="w"
        ).pack(anchor="w", pady=(5, 0))
       
        # فرم ویرایش
        form_frame = tk.Frame(main_frame, bg="white")
        form_frame.pack(fill=tk.X)
       
        # عملیات
        tk.Label(
            form_frame,
            text="عملیات:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=5)
       
        self.operation_var = tk.StringVar(value="تنظیم")
        operation_combo = ttk.Combobox(
            form_frame,
            textvariable=self.operation_var,
            values=["تنظیم", "افزایش", "کاهش"],
            state="readonly",
            width=15,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        operation_combo.grid(row=0, column=1, sticky="w", pady=5, padx=(10, 0))
       
        # مقدار جدید
        tk.Label(
            form_frame,
            text="مقدار (سیر):",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=1, column=0, sticky="w", pady=5)
       
        self.new_quantity_var = tk.StringVar()
        new_quantity_entry = ttk.Entry(
            form_frame,
            textvariable=self.new_quantity_var,
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL)
        )
        new_quantity_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=(10, 0))
       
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
       
        def save_inventory():
            """ذخیره تغییرات موجودی"""
            try:
                operation = self.operation_var.get()
                new_quantity = float(self.new_quantity_var.get().strip().replace(',', ''))
               
                if new_quantity < 0:
                    messagebox.showerror("خطا", "مقدار نمی‌تواند منفی باشد")
                    return
               
                # محاسبه مقدار نهایی
                if operation == "تنظیم":
                    final_quantity = new_quantity
                elif operation == "افزایش":
                    final_quantity = current_quantity + new_quantity
                else:  # کاهش
                    final_quantity = current_quantity - new_quantity
                    if final_quantity < 0:
                        if not messagebox.askyesno("هشدار",
                            "موجودی منفی می‌شود. آیا ادامه می‌دهید؟"):
                            return
               
                # بروزرسانی در دیتابیس
                # بررسی وجود رکورد موجودی
                check_query = "SELECT COUNT(*) FROM inventory WHERE product_id = :id"
                exists = db.execute_query(check_query, (product_id,))[0][0]
               
                if exists > 0:
                    # بروزرسانی موجودی
                    update_query = """
                    UPDATE inventory
                    SET quantity_seer = :quantity, last_updated = SYSDATE
                    WHERE product_id = :id
                    """
                    affected = db.execute_update(update_query, (final_quantity, product_id))
                else:
                    # افزودن موجودی جدید
                    insert_query = """
                    INSERT INTO inventory (inventory_id, product_id, quantity_seer)
                    VALUES (seq_inventory.NEXTVAL, :id, :quantity)
                    """
                    affected = db.execute_update(insert_query, (product_id, final_quantity))
               
                if affected > 0:
                    # ثبت لاگ (اختیاری)
                    notes = notes_text.get("1.0", tk.END).strip()
                    if notes:
                        # می‌توانید جدولی برای لاگ تغییرات موجودی ایجاد کنید
                        pass
                   
                    messagebox.showinfo("موفقیت", f"موجودی با موفقیت به {final_quantity:,.2f} سیر بروزرسانی شد")
                    dialog.destroy()
                    self.load_data()
                else:
                    messagebox.showerror("خطا", "خطا در بروزرسانی موجودی")
                   
            except ValueError:
                messagebox.showerror("خطا", "لطفاً مقدار را به صورت عددی وارد کنید")
                new_quantity_entry.focus()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در بروزرسانی موجودی: {str(e)}")
       
        # دکمه ذخیره
        save_button = tk.Button(
            button_frame,
            text="💾 ذخیره تغییرات",
            command=save_inventory,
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
        new_quantity_entry.focus()
       
        # کلیدهای میانبر
        dialog.bind('<Return>', lambda e: save_inventory())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
   
    def generate_report(self):
        """ایجاد گزارش موجودی"""
        try:
            # دریافت داده‌ها
            query = """
            SELECT
                p.product_name,
                pt.type_name,
                i.quantity_seer,
                p.current_buy_price,
                (i.quantity_seer * p.current_buy_price) as inventory_value
            FROM inventory i
            JOIN products p ON i.product_id = p.product_id
            JOIN product_types pt ON p.product_type_id = pt.product_type_id
            WHERE p.is_active = 'Y'
            ORDER BY i.quantity_seer
            """
           
            result = db.execute_query(query)
           
            if not result:
                messagebox.showinfo("اطلاع", "داده‌ای برای گزارش وجود ندارد")
                return
           
            # محاسبات
            total_quantity = sum(row[2] for row in result if row[2])
            total_value = sum(row[4] for row in result if row[4])
            low_stock_count = sum(1 for row in result if row[2] and row[2] < 50)
           
            # ایجاد گزارش
            report_text = "📊 گزارش موجودی انبار\n"
            report_text += "=" * 50 + "\n\n"
            report_text += f"تاریخ گزارش: {pd.Timestamp.now().strftime('%Y/%m/%d %H:%M')}\n"
            report_text += f"تعداد محصولات: {len(result)}\n"
            report_text += f"کل موجودی: {total_quantity:,.2f} سیر\n"
            report_text += f"ارزش کل موجودی: {total_value:,.0f} افغانی\n"
            report_text += f"محصولات با موجودی کم (کمتر از 50 سیر): {low_stock_count}\n\n"
            report_text += "=" * 50 + "\n"
            report_text += "لیست محصولات:\n\n"
           
            for i, row in enumerate(result, 1):
                status = "⚠️ کم" if row[2] and row[2] < 50 else "✅ نرمال"
                report_text += f"{i}. {row[0]} ({row[1]})\n"
                report_text += f"   موجودی: {row[2]:,.2f} سیر | "
                report_text += f"قیمت: {row[3]:,.0f} افغانی | "
                report_text += f"ارزش: {row[4]:,.0f} افغانی | "
                report_text += f"وضعیت: {status}\n\n"
           
            # نمایش گزارش
            self.show_report_window(report_text)
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ایجاد گزارش: {str(e)}")
   
    def show_report_window(self, report_text):
        """نمایش پنجره گزارش"""
        dialog = tk.Toplevel(self)
        dialog.title("گزارش موجودی انبار")
        dialog.geometry("700x500")
        dialog.configure(bg="white")
        dialog.transient(self)
       
        # فریم اصلی
        main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
       
        # عنوان
        title_label = tk.Label(
            main_frame,
            text="گزارش موجودی انبار",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(0, 10))
       
        # Text widget برای نمایش گزارش
        text_frame = tk.Frame(main_frame, bg="white")
        text_frame.pack(fill=tk.BOTH, expand=True)
       
        text_widget = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=("Courier New", 10),
            bg="white",
            fg="#333",
            padx=10,
            pady=10
        )
        text_widget.insert("1.0", report_text)
        text_widget.config(state="disabled")
       
        # Scrollbar
        scrollbar = ttk.Scrollbar(text_frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
       
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
       
        # دکمه‌ها
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(pady=(10, 0))
       
        def save_to_file():
            """ذخیره گزارش در فایل"""
            from tkinter import filedialog
            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="ذخیره گزارش"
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
            text="💾 ذخیره در فایل",
            command=save_to_file,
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