# utils/backup.py
import os
import shutil
from datetime import datetime
import zipfile
from database import db
import pandas as pd
from config import app_config


class DatabaseBackup:
    """کلاس مدیریت پشتیبان‌گیری"""
   
    def __init__(self, backup_dir="backups"):
        self.backup_dir = backup_dir
        self.create_backup_dir()
   
    def create_backup_dir(self):
        """ایجاد دایرکتوری پشتیبان"""
        if not os.path.exists(self.backup_dir):
            os.makedirs(self.backup_dir)
   
    def create_backup(self) -> bool:
        """ایجاد پشتیبان از دیتابیس"""
        try:
            # تاریخ و زمان فعلی
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(self.backup_dir, f"backup_{timestamp}.zip")
           
            # لیست جدول‌ها
            tables = [
                "suppliers", "merchants", "product_types", "products",
                "purchases", "sales", "inventory", "capital",
                "daily_expenses", "other_incomes"
            ]
           
            # ایجاد فایل زیپ
            with zipfile.ZipFile(backup_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # برای هر جدول، داده‌ها را ذخیره کن
                for table in tables:
                    try:
                        df = db.get_table_data(table, limit=100000)  # محدودیت برای پشتیبان
                        if not df.empty:
                            # ذخیره به صورت CSV
                            csv_file = f"{table}_{timestamp}.csv"
                            csv_path = os.path.join(self.backup_dir, csv_file)
                            df.to_csv(csv_path, index=False, encoding='utf-8')
                           
                            # اضافه کردن به زیپ
                            zipf.write(csv_path, csv_file)
                           
                            # حذف فایل موقت
                            os.remove(csv_path)
                           
                    except Exception as e:
                        print(f"خطا در پشتیبان‌گیری از جدول {table}: {str(e)}")
               
                # ذخیره metadata
                metadata = {
                    "backup_time": timestamp,
                    "app_name": app_config.APP_NAME,
                    "app_version": app_config.APP_VERSION,
                    "tables_backed_up": tables
                }
               
                import json
                metadata_str = json.dumps(metadata, indent=2, ensure_ascii=False)
                zipf.writestr("metadata.json", metadata_str)
           
            print(f"✅ پشتیبان‌گیری با موفقیت انجام شد: {backup_file}")
            return True
           
        except Exception as e:
            print(f"❌ خطا در پشتیبان‌گیری: {str(e)}")
            return False
   
    def list_backups(self):
        """لیست پشتیبان‌های موجود"""
        if not os.path.exists(self.backup_dir):
            return []
       
        backups = []
        for file in os.listdir(self.backup_dir):
            if file.endswith('.zip'):
                file_path = os.path.join(self.backup_dir, file)
                file_size = os.path.getsize(file_path) / (1024 * 1024)  # به مگابایت
                backups.append({
                    'filename': file,
                    'size_mb': round(file_size, 2),
                    'path': file_path
                })
       
        return backups