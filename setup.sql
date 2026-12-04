-- KONBINI (CONVENIENCE STORE) MANAGEMENT SYSTEM
-- Run once:  sudo mysql < setup.sql

CREATE DATABASE IF NOT EXISTS store_db;
USE store_db;

-- A separate MySQL user for Python (so we don't use root)
CREATE USER IF NOT EXISTS 'store_user'@'localhost' IDENTIFIED BY 'store123';
GRANT ALL PRIVILEGES ON store_db.* TO 'store_user'@'localhost';
FLUSH PRIVILEGES;

DROP TABLE IF EXISTS sale_items;
DROP TABLE IF EXISTS sales;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS staff;

-- 1. Staff who work at the register
CREATE TABLE staff (
    staff_id INT AUTO_INCREMENT PRIMARY KEY,
    name     VARCHAR(40) NOT NULL,
    username VARCHAR(20) NOT NULL UNIQUE,
    password VARCHAR(64) NOT NULL            -- saved as a SHA2 hash
);

-- 2. Items on the shelves (expiry_date is only for fresh food)
CREATE TABLE products (
    product_id    INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(40) NOT NULL,
    category      VARCHAR(20) NOT NULL,
    price         INT NOT NULL,                -- in rupees
    stock         INT NOT NULL,
    reorder_level INT NOT NULL,
    expiry_date   DATE,                        -- NULL = does not expire soon
    CHECK (stock >= 0)                         -- stock can never go negative
);

-- 3. One row per bill (receipt)
CREATE TABLE sales (
    sale_id   INT AUTO_INCREMENT PRIMARY KEY,
    sale_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    staff_id  INT NOT NULL,
    total     INT NOT NULL,
    FOREIGN KEY (staff_id) REFERENCES staff(staff_id)
);

-- 4. One row per item on a bill
CREATE TABLE sale_items (
    item_id    INT AUTO_INCREMENT PRIMARY KEY,
    sale_id    INT NOT NULL,
    product_id INT NOT NULL,
    quantity   INT NOT NULL,
    price      INT NOT NULL,                   -- price at the time of sale
    FOREIGN KEY (sale_id)    REFERENCES sales(sale_id),
    FOREIGN KEY (product_id) REFERENCES products(product_id)
);

-- ---------- Sample data ----------
-- Logins:  alex / store123   and   maria / store123
INSERT INTO staff (name, username, password) VALUES
('Alex Johnson', 'alex',  SHA2('store123', 256)),
('Maria Garcia', 'maria', SHA2('store123', 256));

INSERT INTO products (name, category, price, stock, reorder_level, expiry_date) VALUES
('Salmon Onigiri',         'Onigiri',  90,  20, 8,  DATE_ADD(CURDATE(), INTERVAL 1 DAY)),
('Tuna Mayo Onigiri',      'Onigiri',  80,  18, 8,  DATE_ADD(CURDATE(), INTERVAL 1 DAY)),
('Paneer Tikka Onigiri',   'Onigiri',  70,   5, 8,  DATE_ADD(CURDATE(), INTERVAL 2 DAY)),
('Chicken Katsu Bento',    'Bento',   250,  10, 5,  DATE_ADD(CURDATE(), INTERVAL 1 DAY)),
('Egg Sandwich',           'Sandwich',120,  12, 5,  DATE_ADD(CURDATE(), INTERVAL 2 DAY)),
('Chicken Katsu Sandwich', 'Sandwich',160,   8, 5,  DATE_ADD(CURDATE(), INTERVAL 1 DAY)),
('Choco Cream Pan',        'Bakery',   70,   9, 5,  DATE_ADD(CURDATE(), INTERVAL 3 DAY)),
('Chicken Gyoza',          'Hot',     120,  15, 6,  NULL),
('Veg Gyoza',              'Hot',      99,  12, 6,  NULL),
('Karaage Chicken Bites',  'Hot',      99,  14, 6,  NULL),
('Yakult',                 'Drinks',   20,  40, 15, NULL),
('Iced Green Tea',         'Drinks',   60,  25, 12, NULL),
('Matcha Latte Bottle',    'Drinks',  130,  14, 8,  NULL),
('Bubble Milk Tea',        'Drinks',  130,   6, 8,  NULL),
('Pocky Strawberry',       'Snacks',   99,  40, 15, NULL),
('Pocky Chocolate',        'Snacks',   99,   4, 15, NULL),
('Hi-Chew Candy',          'Snacks',   60,  35, 15, NULL),
('Matcha KitKat',          'Sweets',  150,  22, 10, NULL),
('Mochi Ice Cream',        'Sweets',  150,  14, 6,  NULL),
('Cup Noodles',            'Instant', 110,  30, 10, NULL);
