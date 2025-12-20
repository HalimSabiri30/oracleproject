
-- فروشندگان (افرادی که از آنها آلو خریداری می‌شود)
CREATE TABLE suppliers (
    supplier_id NUMBER PRIMARY KEY,
    supplier_name VARCHAR2(100) NOT NULL,
    phone_number VARCHAR2(20),
    address VARCHAR2(200),
    status VARCHAR2(20) DEFAULT 'ACTIVE',
    created_date DATE DEFAULT SYSDATE
);

/-- تجار (کسانی که به آنها آلو فروخته می‌شود)
CREATE TABLE merchants (
    merchant_id NUMBER PRIMARY KEY,
    merchant_name VARCHAR2(100) NOT NULL,
    phone_number VARCHAR2(20),
    address VARCHAR2(200),
    status VARCHAR2(20) DEFAULT 'ACTIVE',
    total_debt NUMBER(12,2) DEFAULT 0, -- کل قرض تاجر
    created_date DATE DEFAULT SYSDATE
);

-- انواع آلو
CREATE TABLE product_types (
    product_type_id NUMBER PRIMARY KEY,
    type_name VARCHAR2(50) NOT NULL UNIQUE,
    description VARCHAR2(200),
    created_date DATE DEFAULT SYSDATE
);

-- محصولات
CREATE TABLE products (
    product_id NUMBER PRIMARY KEY,
    product_type_id NUMBER NOT NULL,
    product_name VARCHAR2(100) NOT NULL,
    unit_of_measure VARCHAR2(10) CHECK (unit_of_measure IN ('SEER', 'BUJI')),
    current_buy_price NUMBER(10,2), -- قیمت خرید کنونی
    current_sell_price NUMBER(10,2), -- قیمت فروش کنونی
    is_active CHAR(1) DEFAULT 'Y' CHECK (is_active IN ('Y', 'N')),
    created_date DATE DEFAULT SYSDATE,
    CONSTRAINT fk_product_type FOREIGN KEY (product_type_id)
    REFERENCES product_types(product_type_id)
);
/
-- ============================================
-- 2. TRANSACTION TABLES (اصلاح شده)
-- ============================================

-- خرید از فروشندگان
CREATE TABLE purchases (
    purchase_id NUMBER PRIMARY KEY,
    supplier_id NUMBER NOT NULL,
    product_id NUMBER NOT NULL,
    purchase_date DATE NOT NULL,
    quantity NUMBER(8,2) NOT NULL,
    unit VARCHAR2(10) CHECK (unit IN ('SEER', 'BUJI')),
    -- تبدیل بوجی به سیر (1 بوجی = 8 سیر)
    quantity_in_seer NUMBER(8,2) NOT NULL,
    price_per_seer NUMBER(10,2) NOT NULL,
    total_amount NUMBER(12,2) NOT NULL,
    payment_method VARCHAR2(20) CHECK (payment_method IN ('نقدی', 'قرض')),
    payment_status VARCHAR2(20) DEFAULT 'PENDING' CHECK (payment_status IN ('COMPLETED', 'PENDING')),
    notes VARCHAR2(500),
    created_date DATE DEFAULT SYSDATE,
    CONSTRAINT fk_purchase_supplier FOREIGN KEY (supplier_id)
    REFERENCES suppliers(supplier_id),
    CONSTRAINT fk_purchase_product FOREIGN KEY (product_id)
    REFERENCES products(product_id)
);

-- فروش به تجار
CREATE TABLE sales (
    sale_id NUMBER PRIMARY KEY,
    merchant_id NUMBER NOT NULL,
    product_id NUMBER NOT NULL,
    sale_date DATE NOT NULL,
    quantity_seer NUMBER(8,2) NOT NULL CHECK (quantity_seer > 0),
    price_per_seer NUMBER(10,2) NOT NULL,
    total_amount NUMBER(12,2) NOT NULL,
    payment_method VARCHAR2(20) CHECK (payment_method IN ('نقدی', 'قرض')),
    payment_status VARCHAR2(20) DEFAULT 'PENDING' CHECK (payment_status IN ('COMPLETED', 'PENDING')),
    notes VARCHAR2(500),
    created_date DATE DEFAULT SYSDATE,
    CONSTRAINT fk_sale_merchant FOREIGN KEY (merchant_id)
    REFERENCES merchants(merchant_id),
    CONSTRAINT fk_sale_product FOREIGN KEY (product_id)
    REFERENCES products(product_id)
);

-- ============================================
-- 3. PAYMENT TABLES (ساده شده)
-- ============================================

-- پرداخت به فروشندگان (برای خریدهای قرضی)
CREATE TABLE supplier_payments (
    payment_id NUMBER PRIMARY KEY,
    purchase_id NUMBER NOT NULL,
    payment_date DATE NOT NULL,
    amount_paid NUMBER(12,2) NOT NULL CHECK (amount_paid > 0),
    notes VARCHAR2(200),
    created_date DATE DEFAULT SYSDATE,
    CONSTRAINT fk_supplier_payment FOREIGN KEY (purchase_id)
    REFERENCES purchases(purchase_id)
);

-- دریافت پول از تجار (برای فروشهای قرضی)
CREATE TABLE merchant_payments (
    payment_id NUMBER PRIMARY KEY,
    sale_id NUMBER NOT NULL,
    payment_date DATE NOT NULL,
    amount_paid NUMBER(12,2) NOT NULL CHECK (amount_paid > 0),
    notes VARCHAR2(200),
    created_date DATE DEFAULT SYSDATE,
    CONSTRAINT fk_merchant_payment FOREIGN KEY (sale_id)
    REFERENCES sales(sale_id)
);

-- ============================================
-- 4. INVENTORY & CAPITAL TABLES (جدید اضافه شد)
-- ============================================

-- جدول سرمایه (سرمایه اولیه و فعلی)
CREATE TABLE capital (
    capital_id NUMBER PRIMARY KEY,
    capital_date DATE NOT NULL,
    initial_capital NUMBER(12,2) NOT NULL, -- سرمایه اولیه
    current_capital NUMBER(12,2) NOT NULL, -- سرمایه کنونی
    description VARCHAR2(200),
    last_updated DATE DEFAULT SYSDATE
);

-- موجودی آلو
CREATE TABLE inventory (
    inventory_id NUMBER PRIMARY KEY,
    product_id NUMBER NOT NULL,
    quantity_seer NUMBER(10,2) NOT NULL,
    last_updated DATE DEFAULT SYSDATE,
    CONSTRAINT fk_inventory_product FOREIGN KEY (product_id)
    REFERENCES products(product_id),
    CONSTRAINT uk_inventory_product UNIQUE (product_id)
);

-- ============================================
-- 5. EXPENSE & INCOME TABLES (جدید اضافه شد)
-- ============================================

-- مصارف روزانه
CREATE TABLE daily_expenses (
    expense_id NUMBER PRIMARY KEY,
    expense_date DATE NOT NULL,
    expense_type VARCHAR2(100) NOT NULL,
    amount NUMBER(10,2) NOT NULL CHECK (amount > 0),
    description VARCHAR2(500),
    created_date DATE DEFAULT SYSDATE
);

-- درآمدهای جانبی
CREATE TABLE other_incomes (
    income_id NUMBER PRIMARY KEY,
    income_date DATE NOT NULL,
    income_type VARCHAR2(100) NOT NULL,
    amount NUMBER(10,2) NOT NULL CHECK (amount > 0),
    description VARCHAR2(500),
    created_date DATE DEFAULT SYSDATE
);

-- ============================================
-- 6. AUDIT TABLES
-- ============================================

-- جدول برای ردیابی تغییرات سرمایه
CREATE TABLE capital_audit (
    audit_id NUMBER PRIMARY KEY,
    capital_id NUMBER,
    old_amount NUMBER(12,2),
    new_amount NUMBER(12,2),
    change_type VARCHAR2(20),
    description VARCHAR2(200),
    created_date DATE DEFAULT SYSDATE
);

-- ============================================
-- 7. SEQUENCES
-- ============================================

CREATE SEQUENCE seq_suppliers START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_merchants START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_product_types START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_products START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_purchases START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_sales START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_supplier_payments START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_merchant_payments START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_capital START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_inventory START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_daily_expenses START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_other_incomes START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE seq_capital_audit START WITH 1 INCREMENT BY 1;

-- ============================================
-- 8. INDEXES FOR PERFORMANCE
-- ============================================

CREATE INDEX idx_purchases_date ON purchases(purchase_date);
CREATE INDEX idx_purchases_supplier ON purchases(supplier_id);
CREATE INDEX idx_sales_date ON sales(sale_date);
CREATE INDEX idx_sales_merchant ON sales(merchant_id);
CREATE INDEX idx_inventory_product ON inventory(product_id);
CREATE INDEX idx_expenses_date ON daily_expenses(expense_date);

-- ============================================
-- 9. TRIGGERS (بهبود یافته)
-- ============================================

-- Trigger برای به‌روزرسانی خودکار موجودی پس از خرید
CREATE OR REPLACE TRIGGER update_inventory_after_purchase
AFTER INSERT ON purchases
FOR EACH ROW
DECLARE
    v_exists NUMBER;
BEGIN
    SELECT COUNT(*) INTO v_exists
    FROM inventory
    WHERE product_id = :NEW.product_id;
  
    IF v_exists > 0 THEN
        UPDATE inventory
        SET quantity_seer = quantity_seer + :NEW.quantity_in_seer,
            last_updated = SYSDATE
        WHERE product_id = :NEW.product_id;
    ELSE
        INSERT INTO inventory (inventory_id, product_id, quantity_seer)
        VALUES (seq_inventory.NEXTVAL, :NEW.product_id, :NEW.quantity_in_seer);
    END IF;
END;
/

-- Trigger برای کاهش موجودی پس از فروش
CREATE OR REPLACE TRIGGER update_inventory_after_sale
AFTER INSERT ON sales
FOR EACH ROW
DECLARE
    v_current_qty NUMBER;
BEGIN
    SELECT quantity_seer INTO v_current_qty
    FROM inventory
    WHERE product_id = :NEW.product_id;
  
    IF v_current_qty >= :NEW.quantity_seer THEN
        UPDATE inventory
        SET quantity_seer = quantity_seer - :NEW.quantity_seer,
            last_updated = SYSDATE
        WHERE product_id = :NEW.product_id;
    ELSE
        RAISE_APPLICATION_ERROR(-20001, 'موجودی کافی نیست!');
    END IF;
END;
/

-- Trigger برای به‌روزرسانی خودکار سرمایه
CREATE OR REPLACE TRIGGER update_capital_after_transaction
AFTER INSERT ON purchases OR sales OR daily_expenses OR other_incomes
DECLARE
    v_total_purchases NUMBER := 0;
    v_total_sales NUMBER := 0;
    v_total_expenses NUMBER := 0;
    v_total_incomes NUMBER := 0;
    v_initial_capital NUMBER := 0;
    v_current_capital NUMBER := 0;
    v_capital_id NUMBER;
BEGIN
    -- یافتن سرمایه اولیه
    SELECT initial_capital INTO v_initial_capital
    FROM capital
    WHERE capital_id = (SELECT MAX(capital_id) FROM capital);
  
    -- محاسبه جمع خریدها
    SELECT COALESCE(SUM(total_amount), 0) INTO v_total_purchases
    FROM purchases
    WHERE payment_method = 'نقدی';
  
    -- محاسبه جمع فروشها
    SELECT COALESCE(SUM(total_amount), 0) INTO v_total_sales
    FROM sales
    WHERE payment_method = 'نقدی';
  
    -- محاسبه جمع مصارف
    SELECT COALESCE(SUM(amount), 0) INTO v_total_expenses
    FROM daily_expenses;
  
    -- محاسبه جمع درآمدهای جانبی
    SELECT COALESCE(SUM(amount), 0) INTO v_total_incomes
    FROM other_incomes;
  
    -- محاسبه سرمایه کنونی
    v_current_capital := v_initial_capital
                       - v_total_purchases
                       + v_total_sales
                       - v_total_expenses
                       + v_total_incomes;
  
    -- به‌روزرسانی سرمایه
    SELECT MAX(capital_id) INTO v_capital_id FROM capital;
   
    IF v_capital_id IS NOT NULL THEN
        UPDATE capital
        SET current_capital = v_current_capital,
            last_updated = SYSDATE
        WHERE capital_id = v_capital_id;
    END IF;
END;
/

-- Trigger برای به‌روزرسانی قرض تاجر
CREATE OR REPLACE TRIGGER update_merchant_debt
AFTER INSERT OR UPDATE ON sales
FOR EACH ROW
BEGIN
    IF :NEW.payment_method = 'قرض' THEN
        UPDATE merchants
        SET total_debt = total_debt + :NEW.total_amount
        WHERE merchant_id = :NEW.merchant_id;
    END IF;
   
    -- اگر پرداخت شد، قرض کم شود
    IF :NEW.payment_status = 'COMPLETED' AND :OLD.payment_status = 'PENDING' THEN
        UPDATE merchants
        SET total_debt = total_debt - :NEW.total_amount
        WHERE merchant_id = :NEW.merchant_id;
    END IF;
END;
/

-- ============================================
-- 10. STORED PROCEDURES (جدید)
-- ============================================

-- Procedure برای ثبت خرید
CREATE OR REPLACE PROCEDURE add_purchase(
    p_supplier_id IN NUMBER,
    p_product_id IN NUMBER,
    p_quantity IN NUMBER,
    p_unit IN VARCHAR2,
    p_price_per_seer IN NUMBER,
    p_payment_method IN VARCHAR2
) AS
    v_quantity_seer NUMBER;
BEGIN
    -- تبدیل به سیر
    IF p_unit = 'BUJI' THEN
        v_quantity_seer := p_quantity * 8; -- 1 بوجی = 8 سیر
    ELSE
        v_quantity_seer := p_quantity;
    END IF;
   
    INSERT INTO purchases (
        purchase_id, supplier_id, product_id, purchase_date,
        quantity, unit, quantity_in_seer, price_per_seer,
        total_amount, payment_method
    ) VALUES (
        seq_purchases.NEXTVAL, p_supplier_id, p_product_id, SYSDATE,
        p_quantity, p_unit, v_quantity_seer, p_price_per_seer,
        (v_quantity_seer * p_price_per_seer), p_payment_method
    );
   
    COMMIT;
END;
/

-- Procedure برای ثبت فروش
CREATE OR REPLACE PROCEDURE add_sale(
    p_merchant_id IN NUMBER,
    p_product_id IN NUMBER,
    p_quantity_seer IN NUMBER,
    p_price_per_seer IN NUMBER,
    p_payment_method IN VARCHAR2
) AS
    v_available_qty NUMBER;
BEGIN
    -- بررسی موجودی
    SELECT quantity_seer INTO v_available_qty
    FROM inventory
    WHERE product_id = p_product_id;
   
    IF v_available_qty < p_quantity_seer THEN
        RAISE_APPLICATION_ERROR(-20002, 'موجودی کافی نیست! موجودی فعلی: ' || v_available_qty || ' سیر');
    END IF;
   
    INSERT INTO sales (
        sale_id, merchant_id, product_id, sale_date,
        quantity_seer, price_per_seer, total_amount, payment_method
    ) VALUES (
        seq_sales.NEXTVAL, p_merchant_id, p_product_id, SYSDATE,
        p_quantity_seer, p_price_per_seer,
        (p_quantity_seer * p_price_per_seer), p_payment_method
    );
   
    COMMIT;
END;
/

-- Procedure برای گزارش مالی روزانه
CREATE OR REPLACE PROCEDURE get_daily_report(
    p_date IN DATE
) AS
    v_total_purchases NUMBER := 0;
    v_total_sales NUMBER := 0;
    v_total_expenses NUMBER := 0;
    v_total_incomes NUMBER := 0;
    v_profit_loss NUMBER := 0;
BEGIN
    -- خریدهای روز
    SELECT COALESCE(SUM(total_amount), 0) INTO v_total_purchases
    FROM purchases
    WHERE TRUNC(purchase_date) = TRUNC(p_date);
   
    -- فروشهای روز
    SELECT COALESCE(SUM(total_amount), 0) INTO v_total_sales
    FROM sales
    WHERE TRUNC(sale_date) = TRUNC(p_date);
   
    -- مصارف روز
    SELECT COALESCE(SUM(amount), 0) INTO v_total_expenses
    FROM daily_expenses
    WHERE TRUNC(expense_date) = TRUNC(p_date);
   
    -- درآمدهای روز
    SELECT COALESCE(SUM(amount), 0) INTO v_total_incomes
    FROM other_incomes
    WHERE TRUNC(income_date) = TRUNC(p_date);
   
    -- محاسبه سود/ضرر
    v_profit_loss := v_total_sales - v_total_purchases - v_total_expenses + v_total_incomes;
   
    -- نمایش گزارش
    DBMS_OUTPUT.PUT_LINE('========== گزارش روزانه ==========');
    DBMS_OUTPUT.PUT_LINE('تاریخ: ' || TO_CHAR(p_date, 'YYYY/MM/DD'));
    DBMS_OUTPUT.PUT_LINE('----------------------------------');
    DBMS_OUTPUT.PUT_LINE('کل خرید: ' || v_total_purchases || ' افغانی');
    DBMS_OUTPUT.PUT_LINE('کل فروش: ' || v_total_sales || ' افغانی');
    DBMS_OUTPUT.PUT_LINE('کل مصارف: ' || v_total_expenses || ' افغانی');
    DBMS_OUTPUT.PUT_LINE('کل درآمدهای جانبی: ' || v_total_incomes || ' افغانی');
    DBMS_OUTPUT.PUT_LINE('----------------------------------');
    DBMS_OUTPUT.PUT_LINE('سود/ضرر خالص: ' || v_profit_loss || ' افغانی');
   
    IF v_profit_loss > 0 THEN
        DBMS_OUTPUT.PUT_LINE('✅ سودده');
    ELSIF v_profit_loss < 0 THEN
        DBMS_OUTPUT.PUT_LINE('❌ ضررده');
    ELSE
        DBMS_OUTPUT.PUT_LINE('⚖️ متوازن');
    END IF;
END;
/

-- ============================================
-- 11. FUNCTIONS (جدید)
-- ============================================

-- Function برای محاسبه سود
CREATE OR REPLACE FUNCTION calculate_profit(
    p_product_id IN NUMBER,
    p_quantity IN NUMBER
) RETURN NUMBER AS
    v_buy_price NUMBER;
    v_sell_price NUMBER;
BEGIN
    SELECT current_buy_price, current_sell_price
    INTO v_buy_price, v_sell_price
    FROM products
    WHERE product_id = p_product_id;
   
    RETURN (v_sell_price - v_buy_price) * p_quantity;
END;
/

-- Function برای گرفتن موجودی کنونی
CREATE OR REPLACE FUNCTION get_current_inventory(
    p_product_id IN NUMBER
) RETURN NUMBER AS
    v_quantity NUMBER;
BEGIN
    SELECT quantity_seer INTO v_quantity
    FROM inventory
    WHERE product_id = p_product_id;
   
    RETURN v_quantity;
EXCEPTION
    WHEN NO_DATA_FOUND THEN
        RETURN 0;
END;
/

-- ============================================
-- 12. USEFUL VIEWS
-- ============================================

-- View برای دیدن موجودی فعلی با جزئیات
CREATE OR REPLACE VIEW vw_current_inventory AS
SELECT
    p.product_id,
    p.product_name,
    pt.type_name,
    i.quantity_seer,
    p.current_buy_price,
    p.current_sell_price,
    (i.quantity_seer * p.current_buy_price) as inventory_value
FROM inventory i
JOIN products p ON i.product_id = p.product_id
JOIN product_types pt ON p.product_type_id = pt.product_type_id
WHERE p.is_active = 'Y'
ORDER BY i.quantity_seer DESC;

-- View برای دیدن قرض‌های تجار
CREATE OR REPLACE VIEW vw_merchant_debts AS
SELECT
    m.merchant_id,
    m.merchant_name,
    m.phone_number,
    m.total_debt,
    (SELECT COUNT(*) FROM sales s
     WHERE s.merchant_id = m.merchant_id
     AND s.payment_status = 'PENDING') as pending_sales
FROM merchants m
WHERE m.status = 'ACTIVE'
AND m.total_debt > 0
ORDER BY m.total_debt DESC;

-- View برای گزارش خریدهای روزانه
CREATE OR REPLACE VIEW vw_daily_purchases AS
SELECT
    TRUNC(purchase_date) as purchase_day,
    COUNT(*) as total_purchases,
    SUM(quantity_in_seer) as total_quantity_seer,
    SUM(total_amount) as total_amount,
    AVG(price_per_seer) as avg_price
FROM purchases
GROUP BY TRUNC(purchase_date)
ORDER BY purchase_day DESC;

-- ============================================
-- 13. SAMPLE DATA
-- ============================================

-- اضافه کردن انواع آلو
INSERT INTO product_types (product_type_id, type_name) VALUES (1, 'آلو کارتنی');
INSERT INTO product_types (product_type_id, type_name) VALUES (2, 'آلو کارتنی عالی');
INSERT INTO product_types (product_type_id, type_name) VALUES (3, 'آلو سیاه');
INSERT INTO product_types (product_type_id, type_name) VALUES (4, 'آلو خوب');
INSERT INTO product_types (product_type_id, type_name) VALUES (5, 'آلو عالی');

-- اضافه کردن محصولات
INSERT INTO products (product_id, product_type_id, product_name, current_buy_price, current_sell_price)
VALUES (1, 1, 'آلو کارتنی معمولی', 100, 130);
INSERT INTO products (product_id, product_type_id, product_name, current_buy_price, current_sell_price)
VALUES (2, 2, 'آلو کارتنی درجه یک', 150, 180);
INSERT INTO products (product_id, product_type_id, product_name, current_buy_price, current_sell_price)
VALUES (3, 3, 'آلو سیاه تازه', 80, 110);
INSERT INTO products (product_id, product_type_id, product_name, current_buy_price, current_sell_price)
VALUES (4, 4, 'آلو خوب خشک', 120, 150);
INSERT INTO products (product_id, product_type_id, product_name, current_buy_price, current_sell_price)
VALUES (5, 5, 'آلو عالی صادراتی', 180, 220);

-- تنظیم سرمایه اولیه
INSERT INTO capital (capital_id, capital_date, initial_capital, current_capital, description)
VALUES (1, SYSDATE, 100000, 100000, 'سرمایه اولیه دکان');

-- ============================================
-- 14. USEFUL QUERIES
-- ============================================

-- مشاهده موجودی کنونی
SELECT * FROM vw_current_inventory;

-- مشاهده قرض‌های تجار
SELECT * FROM vw_merchant_debts;

-- گزارش خریدهای 7 روز گذشته
SELECT * FROM vw_daily_purchases
WHERE purchase_day >= TRUNC(SYSDATE) - 7;

-- مشاهده فروش‌های قرضی پرداخت نشده
SELECT
    s.sale_id,
    m.merchant_name,
    p.product_name,
    s.quantity_seer,
    s.total_amount,
    s.sale_date
FROM sales s
JOIN merchants m ON s.merchant_id = m.merchant_id
JOIN products p ON s.product_id = p.product_id
WHERE s.payment_method = 'قرض'
AND s.payment_status = 'PENDING'
ORDER BY s.sale_date;

COMMIT;