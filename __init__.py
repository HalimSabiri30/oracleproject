# gui/modules/__init__.py
"""
ماژول‌های سیستم مدیریت آلو
"""

from .suppliers import SuppliersModule
from .merchants import MerchantsModule
from .products import ProductsModule
from .purchases import PurchasesModule
from .sales import SalesModule
from .inventory import InventoryModule
from .payments import PaymentsModule
from .capital import CapitalModule
from .expenses import ExpensesModule
from .reports import ReportsModule

__all__ = [
    'SuppliersModule',
    'MerchantsModule',
    'ProductsModule',
    'PurchasesModule',
    'SalesModule',
    'InventoryModule',
    'PaymentsModule',
    'CapitalModule',
    'ExpensesModule',
    'ReportsModule'
]