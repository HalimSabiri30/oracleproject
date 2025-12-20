# config.py
import os
from dataclasses import dataclass

@dataclass
class DatabaseConfig:
    """تنظیمات اتصال به پایگاه داده Oracle"""
    HOST: str = "localhost"
    PORT: str = "1521"
    SERVICE_NAME: str = "free"
    USERNAME: str = "c##sabir" 
    PASSWORD: str = "sabiri123"
   
    @property
    def dsn(self) -> str:
        """تهیه DSN برای اتصال"""
        return f"{self.HOST}:{self.PORT}/{self.SERVICE_NAME}"
   
    @property
    def connection_string(self) -> str:
        """تهیه رشته اتصال کامل"""
        return f"{self.USERNAME}/{self.PASSWORD}@{self.dsn}"


@dataclass
class AppConfig:
    """تنظیمات برنامه"""
    APP_NAME: str = "سیستم مدیریت آلو"
    APP_VERSION: str = "1.0.0"
    COMPANY_NAME: str = "فروشگاه آلو برادران"
    DEFAULT_CURRENCY: str = "افغانی"
   
    # تنظیمات پنجره
    WINDOW_WIDTH: int = 1200
    WINDOW_HEIGHT: int = 700
    MIN_WIDTH: int = 800
    MIN_HEIGHT: int = 600
   
    # رنگ‌ها
    PRIMARY_COLOR: str = "#2E86AB"
    SECONDARY_COLOR: str = "#A23B72"
    SUCCESS_COLOR: str = "#28A745"
    DANGER_COLOR: str = "#DC3545"
    WARNING_COLOR: str = "#FFC107"
    INFO_COLOR: str = "#17A2B8"
   
    # فونت‌ها
    FONT_NAME: str = "Tahoma"
    FONT_SIZE_NORMAL: int = 10
    FONT_SIZE_LARGE: int = 12
    FONT_SIZE_TITLE: int = 14


# ایجاد نمونه از تنظیمات
db_config = DatabaseConfig()
app_config = AppConfig()