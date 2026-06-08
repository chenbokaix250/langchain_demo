CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT NOT NULL,
    product TEXT NOT NULL,
    sales INTEGER NOT NULL,
    date TEXT NOT NULL
);

INSERT INTO sales (city, product, sales, date) VALUES
('北京', '产品A', 500, '2024-01'),
('北京', '产品B', 300, '2024-01'),
('上海', '产品A', 400, '2024-01'),
('上海', '产品B', 350, '2024-01'),
('广州', '产品A', 200, '2024-01'),
('广州', '产品B', 150, '2024-01'),
('深圳', '产品A', 600, '2024-01'),
('深圳', '产品B', 450, '2024-01');