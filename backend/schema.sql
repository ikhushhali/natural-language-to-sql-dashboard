CREATE DATABASE sales_dashboard;
USE sales_dashboard;

CREATE TABLE customers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100),
  city VARCHAR(50)
);

CREATE TABLE products (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100),
  price DECIMAL(10,2)
);

INSERT INTO customers (name, city) VALUES
('Asha','Delhi'), ('Ravi','Nagpur'), ('Meena','Pune'), ('John','Mumbai');

INSERT INTO products (name, price) VALUES
('Laptop',55000), ('Phone',18000), ('Headphones',2500), ('Desk',7000), ('Monitor',12000);


#orders batata hai kisne aur kab kharida.
#order_items batata hai kya aur kitna kharida.
USE sales_dashboard;

CREATE TABLE orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT,
  order_date DATE,
  FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE order_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT,
  product_id INT,
  quantity INT,
  unit_price DECIMAL(10,2),
  FOREIGN KEY (order_id) REFERENCES orders(id),
  FOREIGN KEY (product_id) REFERENCES products(id)
);

INSERT INTO orders (customer_id, order_date) VALUES
(1, CURDATE()), (2, CURDATE() - INTERVAL 5 DAY), (1, CURDATE() - INTERVAL 40 DAY);

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1,1,1,55000), (1,3,2,2500), (2,2,1,18000), (3,5,2,12000);

USE sales_dashboard;

CREATE TABLE orders (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT,
  order_date DATE,
  FOREIGN KEY (customer_id) REFERENCES customers(id)
);

CREATE TABLE order_items (
  id INT AUTO_INCREMENT PRIMARY KEY,
  order_id INT,
  product_id INT,
  quantity INT,
  unit_price DECIMAL(10,2),
  FOREIGN KEY (order_id) REFERENCES orders(id),
  FOREIGN KEY (product_id) REFERENCES products(id)
);

INSERT INTO orders (customer_id, order_date) VALUES
(1, CURDATE()), (2, CURDATE() - INTERVAL 5 DAY), (1, CURDATE() - INTERVAL 40 DAY);

INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1,1,1,55000), (1,3,2,2500), (2,2,1,18000), (3,5,2,12000);

SELECT p.name, SUM(oi.quantity * oi.unit_price) AS total_sales
FROM order_items oi
JOIN products p ON p.id = oi.product_id
GROUP BY p.name
ORDER BY total_sales DESC;

# by this initial record will be same
CREATE USER 'readonly_user'@'localhost' IDENTIFIED BY 'readonly_pass';
GRANT SELECT ON sales_dashboard.* TO 'readonly_user'@'localhost';

ALTER USER 'readonly_user'@'localhost' IDENTIFIED BY 'readonly_pass';
GRANT SELECT ON sales_dashboard.* TO 'readonly_user'@'localhost';
