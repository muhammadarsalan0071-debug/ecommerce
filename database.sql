-- ============================================================
--  ShopFlask E-commerce Database Setup
--  Run this file in phpMyAdmin or MySQL terminal
-- ============================================================

-- 1. Create & select the database
CREATE DATABASE IF NOT EXISTS ecommerce CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ecommerce;

-- 2. Users
CREATE TABLE IF NOT EXISTS users (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  name        VARCHAR(100)  NOT NULL,
  email       VARCHAR(150)  UNIQUE NOT NULL,
  password    VARCHAR(255)  NOT NULL,
  role        ENUM('customer','admin') DEFAULT 'customer',
  otp         VARCHAR(10)   DEFAULT NULL,
  otp_expiry  DATETIME      DEFAULT NULL,
  created_at  TIMESTAMP     DEFAULT CURRENT_TIMESTAMP
);

-- 3. Categories
CREATE TABLE IF NOT EXISTS categories (
  id    INT AUTO_INCREMENT PRIMARY KEY,
  name  VARCHAR(100) NOT NULL
);

-- 4. Products
CREATE TABLE IF NOT EXISTS products (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  name         VARCHAR(200) NOT NULL,
  description  TEXT,
  price        DECIMAL(10,2) NOT NULL,
  stock        INT           DEFAULT 0,
  image_url    VARCHAR(300)  DEFAULT NULL,
  category_id  INT           DEFAULT NULL,
  created_at   TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE SET NULL
);

-- 5. Cart Items
CREATE TABLE IF NOT EXISTS cart_items (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  user_id     INT NOT NULL,
  product_id  INT NOT NULL,
  quantity    INT DEFAULT 1,
  FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
  FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- 6. Orders
CREATE TABLE IF NOT EXISTS orders (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  user_id     INT NOT NULL,
  total       DECIMAL(10,2),
  status      ENUM('pending','paid','shipped','delivered','cancelled') DEFAULT 'pending',
  created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 7. Order Items
CREATE TABLE IF NOT EXISTS order_items (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  order_id    INT NOT NULL,
  product_id  INT NOT NULL,
  quantity    INT,
  unit_price  DECIMAL(10,2),
  FOREIGN KEY (order_id)   REFERENCES orders(id)   ON DELETE CASCADE,
  FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- ============================================================
--  Sample Data (delete this section in production)
-- ============================================================

INSERT INTO categories (name) VALUES
  ('Electronics'),
  ('Clothing'),
  ('Books'),
  ('Home & Kitchen');

INSERT INTO products (name, description, price, stock, image_url, category_id) VALUES
  ('Wireless Earbuds',    'High quality sound, 24hr battery life',     2999.00, 50, 'https://images.unsplash.com/photo-1585386959984-a4155224a1ad?w=400', 1),
  ('USB-C Hub',           '7-in-1 hub with HDMI, USB 3.0, SD card',   1499.00, 30, 'https://images.unsplash.com/photo-1618384887929-16ec33fab9ef?w=400', 1),
  ('Cotton T-Shirt',      'Comfortable everyday wear, multiple colors',  799.00, 100,'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400', 2),
  ('Python Programming',  'Learn Python from scratch - bestseller',      599.00, 20, 'https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=400', 3),
  ('Coffee Mug',          'Ceramic mug, 350ml, dishwasher safe',         349.00, 75, 'https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?w=400', 4);

-- Admin user (password = admin123)
-- bcrypt hash of "admin123" — change this password after first login!
INSERT INTO users (name, email, password, role) VALUES
  ('Admin', 'admin@shop.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj4J/HS8KFRi', 'admin');

-- ============================================================
SELECT 'Database setup complete!' AS status;

-- ============================================================
--  V2 Additions — Reviews, Wishlist, Product Images, Contact
-- ============================================================
USE ecommerce;

-- Add profile columns to users
ALTER TABLE users
  ADD COLUMN IF NOT EXISTS phone   VARCHAR(20)  DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS city    VARCHAR(100) DEFAULT NULL,
  ADD COLUMN IF NOT EXISTS address TEXT         DEFAULT NULL;

-- Product reviews
CREATE TABLE IF NOT EXISTS reviews (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  product_id  INT NOT NULL,
  user_id     INT NOT NULL,
  rating      TINYINT NOT NULL CHECK (rating BETWEEN 1 AND 5),
  comment     TEXT,
  created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY one_review (product_id, user_id),
  FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
  FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE
);

-- Product image gallery (multiple images per product)
CREATE TABLE IF NOT EXISTS product_images (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  product_id  INT NOT NULL,
  image_url   VARCHAR(500) NOT NULL,
  sort_order  INT DEFAULT 0,
  FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- Wishlist
CREATE TABLE IF NOT EXISTS wishlist (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  user_id     INT NOT NULL,
  product_id  INT NOT NULL,
  added_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY one_wish (user_id, product_id),
  FOREIGN KEY (user_id)    REFERENCES users(id)    ON DELETE CASCADE,
  FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- Contact messages
CREATE TABLE IF NOT EXISTS contact_messages (
  id         INT AUTO_INCREMENT PRIMARY KEY,
  name       VARCHAR(100) NOT NULL,
  email      VARCHAR(150) NOT NULL,
  subject    VARCHAR(200),
  message    TEXT NOT NULL,
  is_read    TINYINT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Sample gallery images for existing products
INSERT IGNORE INTO product_images (product_id, image_url, sort_order) VALUES
(1,'https://images.unsplash.com/photo-1585386959984-a4155224a1ad?w=600',0),
(1,'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=600',1),
(1,'https://images.unsplash.com/photo-1572635196237-14b3f281503f?w=600',2),
(2,'https://images.unsplash.com/photo-1618384887929-16ec33fab9ef?w=600',0),
(2,'https://images.unsplash.com/photo-1547394765-185e1e68f34e?w=600',1),
(3,'https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=600',0),
(3,'https://images.unsplash.com/photo-1503341733017-1901578f9f1e?w=600',1),
(4,'https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=600',0),
(4,'https://images.unsplash.com/photo-1512820790803-83ca734da794?w=600',1),
(5,'https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?w=600',0),
(5,'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=600',1);

-- Sample reviews
INSERT IGNORE INTO reviews (product_id, user_id, rating, comment) VALUES
(1, 1, 5, 'Excellent sound quality! The bass is deep and the battery lasts all day. Highly recommend.'),
(2, 1, 4, 'Great hub, works perfectly with my laptop. Fast transfer speeds. Lost one star for the price.');

SELECT 'V2 tables created!' AS status;
