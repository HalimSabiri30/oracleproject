# gui/modules/capital.py
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from database import db
from config import app_config
from datetime import datetime


class CapitalModule(tk.Frame):
    """ماژول مدیریت سرمایه"""
   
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
            text="مدیریت سرمایه",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(anchor="w", pady=(0, 20))
       
        # کارت‌های سرمایه
        cards_frame = tk.Frame(main_frame, bg="white")
        cards_frame.pack(fill=tk.X, pady=(0, 20))
       
        # کارت سرمایه اولیه
        initial_card = self.create_capital_card(
            cards_frame,
            "💰 سرمایه اولیه",
            self.initial_capital_var,
            "#2E86AB"
        )
        initial_card.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
       
        # کارت سرمایه فعلی
        current_card = self.create_capital_card(
            cards_frame,
            "📈 سرمایه فعلی",
            self.current_capital_var,
            "#28A745"
        )
        current_card.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
       
        # کارت تغییرات
        change_card = self.create_capital_card(
            cards_frame,
            "📊 تغییرات سرمایه",
            self.change_capital_var,
            "#FFC107"
        )
        change_card.pack(side=tk.LEFT, fill=tk.X, expand=True)
       
        # فریم عملیات
        operations_frame = tk.LabelFrame(
            main_frame,
            text="عملیات سرمایه",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR,
            bd=1,
            relief=tk.RAISED
        )
        operations_frame.pack(fill=tk.X, pady=(0, 20))
       
        # دکمه‌ها
        buttons_frame = tk.Frame(operations_frame, bg="white", padx=20, pady=20)
        buttons_frame.pack()
       
        tk.Button(
            buttons_frame,
            text="➕ تنظیم سرمایه جدید",
            command=self.set_new_capital,
            bg=app_config.SUCCESS_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=10)
       
        tk.Button(
            buttons_frame,
            text="✏️ به‌روزرسانی سرمایه",
            command=self.update_capital,
            bg=app_config.WARNING_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=10)
       
        tk.Button(
            buttons_frame,
            text="📊 گزارش سرمایه",
            command=self.generate_report,
            bg=app_config.INFO_COLOR,
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=10)
       
        tk.Button(
            buttons_frame,
            text="🔄 بروزرسانی",
            command=self.load_data,
            bg="#6f42c1",
            fg="white",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=10)
       
        # Treeview برای تاریخچه سرمایه
        tree_frame = tk.LabelFrame(
            main_frame,
            text="تاریخچه سرمایه",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR,
            bd=1,
            relief=tk.RAISED
        )
        tree_frame.pack(fill=tk.BOTH, expand=True)
       
        self.create_treeview(tree_frame)
   
    def create_capital_card(self, parent, title, text_var, color):
        """ایجاد کارت سرمایه"""
        card = tk.Frame(parent, bg=color, bd=0, relief=tk.RAISED)
       
        # هدر
        header = tk.Frame(card, bg=color, height=40)
        header.pack(fill=tk.X)
       
        tk.Label(
            header,
            text=title,
            font=(app_config.FONT_NAME, 12, "bold"),
            bg=color,
            fg="white",
            padx=10,
            pady=5
        ).pack()
       
        # بدنه
        body = tk.Frame(card, bg="white", padx=15, pady=15)
        body.pack(fill=tk.BOTH, expand=True)
       
        tk.Label(
            body,
            textvariable=text_var,
            font=(app_config.FONT_NAME, 16, "bold"),
            bg="white",
            fg=color
        ).pack()
       
        return card
   
    def create_treeview(self, parent):
        """ایجاد Treeview برای تاریخچه سرمایه"""
        # فریم Treeview
        tree_frame = tk.Frame(parent, bg="white", padx=10, pady=10)
        tree_frame.pack(fill=tk.BOTH, expand=True)
       
        columns = ('ID', 'تاریخ', 'سرمایه اولیه', 'سرمایه فعلی', 'تغییرات', 'توضیحات', 'آخرین بروزرسانی')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            height=8
        )
       
        column_widths = [50, 100, 100, 100, 80, 150, 120]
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
   
    def load_data(self):
        """بارگذاری داده‌های سرمایه"""
        try:
            # دریافت آخرین سرمایه
            query = """
            SELECT initial_capital, current_capital, description
            FROM capital
            WHERE capital_id = (SELECT MAX(capital_id) FROM capital)
            """
            result = db.execute_query(query)
           
            # متغیرهای متن
            self.initial_capital_var = tk.StringVar()
            self.current_capital_var = tk.StringVar()
            self.change_capital_var = tk.StringVar()
           
            if result:
                initial, current, description = result[0]
                change = current - initial
                change_percent = (change / initial * 100) if initial != 0 else 0
               
                self.initial_capital_var.set(f"{initial:,.0f} افغانی")
                self.current_capital_var.set(f"{current:,.0f} افغانی")
               
                if change >= 0:
                    self.change_capital_var.set(f"+{change:,.0f} ({change_percent:+.1f}%)")
                else:
                    self.change_capital_var.set(f"{change:,.0f} ({change_percent:+.1f}%)")
            else:
                self.initial_capital_var.set("۰ افغانی")
                self.current_capital_var.set("۰ افغانی")
                self.change_capital_var.set("۰ افغانی")
           
            # پاک کردن Treeview
            for item in self.tree.get_children():
                self.tree.delete(item)
           
            # بارگذاری تاریخچه
            history_query = """
            SELECT capital_id, capital_date, initial_capital,
                   current_capital, description, last_updated
            FROM capital
            ORDER BY capital_id DESC
            """
            history_result = db.execute_query(history_query)
           
            for row in history_result:
                capital_id, cap_date, initial, current, description, last_updated = row
                change = current - initial
               
                values = (
                    int(capital_id),
                    cap_date.strftime('%Y/%m/%d') if cap_date else '-',
                    f"{initial:,.0f}",
                    f"{current:,.0f}",
                    f"{change:+,.0f}",
                    description or '-',
                    last_updated.strftime('%Y/%m/%d %H:%M') if last_updated else '-'
                )
                self.tree.insert('', tk.END, values=values)
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری داده‌ها: {str(e)}")
   
    def set_new_capital(self):
        """تنظیم سرمایه جدید"""
        dialog = tk.Toplevel(self)
        dialog.title("تنظیم سرمایه جدید")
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
            text="تنظیم سرمایه جدید",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(0, 20))
       
        # فرم
        form_frame = tk.Frame(main_frame, bg="white")
        form_frame.pack(fill=tk.X)
       
        # مبلغ سرمایه
        tk.Label(
            form_frame,
            text="مبلغ سرمایه *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=5)
       
        amount_var = tk.StringVar()
        amount_entry = ttk.Entry(form_frame, textvariable=amount_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        amount_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # تاریخ
        tk.Label(
            form_frame,
            text="تاریخ:",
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
       
        def save_capital():
            try:
                amount = float(amount_var.get().strip().replace(',', ''))
                if amount <= 0:
                    messagebox.showerror("خطا", "مبلغ سرمایه باید بزرگتر از صفر باشد")
                    amount_entry.focus()
                    return
               
                # ثبت سرمایه جدید
                query = """
                INSERT INTO capital (
                    capital_id, capital_date, initial_capital,
                    current_capital, description
                ) VALUES (
                    seq_capital.NEXTVAL, TO_DATE(:date, 'YYYY/MM/DD'), :amount,
                    :amount, :description
                )
                """
               
                affected = db.execute_update(query, (
                    date_var.get(),
                    amount,
                    amount,
                    notes_text.get("1.0", tk.END).strip() or None
                ))
               
                if affected > 0:
                    messagebox.showinfo("موفقیت", f"سرمایه {amount:,.0f} افغانی با موفقیت ثبت شد")
                    dialog.destroy()
                    self.load_data()
                else:
                    messagebox.showerror("خطا", "خطا در ثبت سرمایه")
                   
            except ValueError:
                messagebox.showerror("خطا", "لطفاً مبلغ را به صورت عددی وارد کنید")
                amount_entry.focus()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در ثبت سرمایه: {str(e)}")
       
        # دکمه‌ها
        tk.Button(
            button_frame,
            text="💾 ثبت سرمایه",
            command=save_capital,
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
       
        dialog.bind('<Return>', lambda e: save_capital())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
   
    def update_capital(self):
        """به‌روزرسانی سرمایه فعلی"""
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("هشدار", "لطفاً یک رکورد سرمایه را انتخاب کنید")
            return
       
        item = self.tree.item(selected_item[0])
        capital_id = item['values'][0]
        current_capital = float(item['values'][3].replace(',', ''))
       
        self.show_update_dialog(capital_id, current_capital)
   
    def show_update_dialog(self, capital_id, current_capital):
        """نمایش دیالوگ به‌روزرسانی سرمایه"""
        dialog = tk.Toplevel(self)
        dialog.title("به‌روزرسانی سرمایه")
        dialog.geometry("400x250")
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
            text="به‌روزرسانی سرمایه فعلی",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(0, 20))
       
        # فرم
        form_frame = tk.Frame(main_frame, bg="white")
        form_frame.pack(fill=tk.X)
       
        # سرمایه فعلی
        tk.Label(
            form_frame,
            text="سرمایه فعلی جدید *:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=0, column=0, sticky="w", pady=5)
       
        amount_var = tk.StringVar(value=str(current_capital))
        amount_entry = ttk.Entry(form_frame, textvariable=amount_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        amount_entry.grid(row=0, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # توضیحات تغییر
        tk.Label(
            form_frame,
            text="علت تغییر:",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL),
            bg="white",
            anchor="w"
        ).grid(row=1, column=0, sticky="w", pady=5)
       
        reason_var = tk.StringVar()
        reason_entry = ttk.Entry(form_frame, textvariable=reason_var, font=(app_config.FONT_NAME, app_config.FONT_SIZE_NORMAL))
        reason_entry.grid(row=1, column=1, sticky="ew", pady=5, padx=(10, 0))
       
        # تنظیم grid
        form_frame.grid_columnconfigure(1, weight=1)
       
  # فریم دکمه‌ها
        button_frame = tk.Frame(main_frame, bg="white")
        button_frame.pack(pady=20)
       
        def update_capital():
            try:
                new_amount = float(amount_var.get().strip().replace(',', ''))
                if new_amount < 0:
                    messagebox.showerror("خطا", "مبلغ سرمایه نمی‌تواند منفی باشد")
                    amount_entry.focus()
                    return
               
                # دریافت سرمایه اولیه
                query = "SELECT initial_capital FROM capital WHERE capital_id = :id"
                result = db.execute_query(query, (capital_id,))
               
                if not result:
                    messagebox.showerror("خطا", "سرمایه یافت نشد")
                    return
               
                initial_capital = result[0][0]
               
                # ثبت در audit table
                audit_query = """
                INSERT INTO capital_audit (
                    audit_id, capital_id, old_amount, new_amount,
                    change_type, description
                ) VALUES (
                    seq_capital_audit.NEXTVAL, :capital_id, :old_amount, :new_amount,
                    'MANUAL_UPDATE', :description
                )
                """
               
                db.execute_update(audit_query, (
                    capital_id,
                    current_capital,
                    new_amount,
                    reason_var.get() or 'بدون توضیح'
                ))
               
                # به‌روزرسانی سرمایه
                update_query = """
                UPDATE capital
                SET current_capital = :amount, last_updated = SYSDATE
                WHERE capital_id = :id
                """
               
                affected = db.execute_update(update_query, (new_amount, capital_id))
               
                if affected > 0:
                    messagebox.showinfo("موفقیت", f"سرمایه با موفقیت به {new_amount:,.0f} افغانی به‌روزرسانی شد")
                    dialog.destroy()
                    self.load_data()
                else:
                    messagebox.showerror("خطا", "خطا در به‌روزرسانی سرمایه")
                   
            except ValueError:
                messagebox.showerror("خطا", "لطفاً مبلغ را به صورت عددی وارد کنید")
                amount_entry.focus()
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در به‌روزرسانی سرمایه: {str(e)}")
       
        # دکمه‌ها
        tk.Button(
            button_frame,
            text="💾 به‌روزرسانی",
            command=update_capital,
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
       
        dialog.bind('<Return>', lambda e: update_capital())
        dialog.bind('<Escape>', lambda e: dialog.destroy())
   
    def generate_report(self):
        """ایجاد گزارش سرمایه"""
        try:
            # دریافت آخرین سرمایه
            query = """
            SELECT initial_capital, current_capital, description, capital_date
            FROM capital
            WHERE capital_id = (SELECT MAX(capital_id) FROM capital)
            """
            result = db.execute_query(query)
           
            if not result:
                messagebox.showinfo("اطلاع", "اطلاعات سرمایه یافت نشد")
                return
           
            initial, current, description, cap_date = result[0]
            change = current - initial
            change_percent = (change / initial * 100) if initial != 0 else 0
           
            # تولید گزارش
            report = f"""🏦 گزارش سرمایه
{'=' * 50}

📅 تاریخ گزارش: {datetime.now().strftime('%Y/%m/%d %H:%M')}
📅 تاریخ ثبت سرمایه: {cap_date.strftime('%Y/%m/%d') if cap_date else '-'}

💰 سرمایه اولیه: {initial:,.0f} افغانی
💰 سرمایه فعلی: {current:,.0f} افغانی
📈 تغییرات سرمایه: {change:+,.0f} افغانی ({change_percent:+.1f}%)

📝 توضیحات: {description or 'بدون توضیح'}

{'─' * 50}
📊 تاریخچه تغییرات:
"""
           
            # دریافت تاریخچه تغییرات
            audit_query = """
            SELECT old_amount, new_amount, change_type, description, created_date
            FROM capital_audit
            ORDER BY created_date DESC
            LIMIT 10
            """
            audit_result = db.execute_query(audit_query)
           
            if audit_result:
                for i, (old_amount, new_amount, change_type, audit_desc, created_date) in enumerate(audit_result, 1):
                    change_amt = new_amount - old_amount
                    report += f"\n{i}. {created_date.strftime('%Y/%m/%d %H:%M') if created_date else '-'}\n"
                    report += f"   از: {old_amount:,.0f} → به: {new_amount:,.0f}\n"
                    report += f"   تغییر: {change_amt:+,.0f}\n"
                    report += f"   نوع: {change_type}\n"
                    report += f"   دلیل: {audit_desc or 'بدون توضیح'}\n"
                    report += f"   {'─' * 40}"
            else:
                report += "\n⚠️ هیچ تغییراتی ثبت نشده است.\n"
           
            # نمایش گزارش
            self.show_report_window(report)
           
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ایجاد گزارش: {str(e)}")
   
    def show_report_window(self, report_text):
        """نمایش پنجره گزارش"""
        dialog = tk.Toplevel(self)
        dialog.title("گزارش سرمایه")
        dialog.geometry("600x500")
        dialog.configure(bg="white")
        dialog.transient(self)
       
        # فریم اصلی
        main_frame = tk.Frame(dialog, bg="white", padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
       
        # عنوان
        title_label = tk.Label(
            main_frame,
            text="گزارش سرمایه",
            font=(app_config.FONT_NAME, app_config.FONT_SIZE_TITLE, "bold"),
            bg="white",
            fg=app_config.PRIMARY_COLOR
        )
        title_label.pack(pady=(0, 10))
       
        # Text widget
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
            from tkinter import filedialog
            file_path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                title="ذخیره گزارش سرمایه"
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
