# database.py
import oracledb
import threading
from typing import Optional, List, Dict, Any, Tuple
from datetime import datetime
import pandas as pd
from config import db_config
import logging
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DatabaseConnection:
    """کلاس مدیریت اتصال به Oracle"""
   
    _instance = None
    _lock = threading.Lock()
   
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
   
    def __init__(self):
        if not hasattr(self, '_connection'):
            self._connection = None
            self._cursor = None
            self._connected = False
   
    def connect(self) -> bool:
        """اتصال به پایگاه داده"""
        try:
            # تنظیم encoding برای پشتیبانی از فارسی
            os.environ['NLS_LANG'] = 'AMERICAN_AMERICA.UTF8'
           
            # اتصال به دیتابیس
            self._connection = oracledb.connect(
                user=db_config.USERNAME,
                password=db_config.PASSWORD,
                dsn=db_config.dsn,
                encoding="UTF-8",
                nencoding="UTF-8"
            )
           
            self._cursor = self._connection.cursor()
            self._connected = True
           
            # تنظیمات session
            self._cursor.execute("ALTER SESSION SET NLS_DATE_FORMAT = 'YYYY/MM/DD HH24:MI:SS'")
            self._cursor.execute("ALTER SESSION SET NLS_NUMERIC_CHARACTERS = '.,'")
           
            logger.info("✅ اتصال به پایگاه داده با موفقیت برقرار شد")
            return True
           
        except oracledb.DatabaseError as e:
            error, = e.args
            logger.error(f"❌ خطا در اتصال به پایگاه داده: {error.message}")
            return False
   
    def disconnect(self):
        """قطع اتصال از پایگاه داده"""
        if self._cursor:
            self._cursor.close()
        if self._connection:
            self._connection.close()
        self._connected = False
        logger.info("🔌 اتصال به پایگاه داده قطع شد")
   
    def is_connected(self) -> bool:
        """بررسی وضعیت اتصال"""
        return self._connected
   
    def execute_query(self, query: str, params: tuple = None) -> List[Tuple]:
        """اجرای کوئری SELECT"""
        try:
            if params:
                self._cursor.execute(query, params)
            else:
                self._cursor.execute(query)
           
            result = self._cursor.fetchall()
            return result
           
        except oracledb.DatabaseError as e:
            error, = e.args
            logger.error(f"❌ خطا در اجرای کوئری: {error.message}")
            raise
   
    def execute_update(self, query: str, params: tuple = None) -> int:
        """اجرای کوئری INSERT/UPDATE/DELETE"""
        try:
            if params:
                self._cursor.execute(query, params)
            else:
                self._cursor.execute(query)
           
            self._connection.commit()
            return self._cursor.rowcount
           
        except oracledb.DatabaseError as e:
            self._connection.rollback()
            error, = e.args
            logger.error(f"❌ خطا در اجرای دستور: {error.message}")
            raise
   
    def execute_procedure(self, procedure_name: str, params: dict):
        """اجرای procedure"""
        try:
            # تبدیل دیکشنری به لیست پارامترها
            param_list = [params.get(key) for key in params.keys()]
            self._cursor.callproc(procedure_name, param_list)
            self._connection.commit()
           
        except oracledb.DatabaseError as e:
            self._connection.rollback()
            error, = e.args
            logger.error(f"❌ خطا در اجرای procedure: {error.message}")
            raise
   
    def get_column_names(self, table_name: str) -> List[str]:
        """دریافت نام ستون‌های یک جدول"""
        try:
            query = f"""
            SELECT column_name
            FROM user_tab_columns
            WHERE table_name = UPPER('{table_name}')
            ORDER BY column_id
            """
            result = self.execute_query(query)
            return [row[0] for row in result]
           
        except Exception as e:
            logger.error(f"❌ خطا در دریافت ستون‌ها: {str(e)}")
            return []
   
    def get_table_data(self, table_name: str, limit: int = 1000) -> pd.DataFrame:
        """دریافت داده‌های یک جدول به صورت DataFrame"""
        try:
            query = f"SELECT * FROM {table_name} WHERE ROWNUM <= {limit} ORDER BY 1"
            result = self.execute_query(query)
            columns = self.get_column_names(table_name)
           
            df = pd.DataFrame(result, columns=columns)
            return df
           
        except Exception as e:
            logger.error(f"❌ خطا در دریافت داده‌های جدول: {str(e)}")
            return pd.DataFrame()
   
    def search_data(self, table_name: str, search_column: str, search_value: str) -> pd.DataFrame:
        """جستجوی داده در جدول"""
        try:
            # بررسی وجود ستون
            columns = self.get_column_names(table_name)
            if search_column not in columns:
                raise ValueError(f"ستون '{search_column}' در جدول '{table_name}' وجود ندارد")
           
            # ایجاد کوئری جستجو
            query = f"""
            SELECT * FROM {table_name}
            WHERE UPPER({search_column}) LIKE UPPER(:search_value)
            ORDER BY 1
            """
           
            result = self.execute_query(query, (f'%{search_value}%',))
            df = pd.DataFrame(result, columns=columns)
            return df
           
        except Exception as e:
            logger.error(f"❌ خطا در جستجو: {str(e)}")
            return pd.DataFrame()


# ایجاد نمونه global از کلاس دیتابیس
db = DatabaseConnection()