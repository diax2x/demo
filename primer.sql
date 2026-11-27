-- CREATE TABLE — создать таблицу.
-- VARCHAR(50) — строка до 50 символов.
-- TEXT — текст.
-- INTEGER — целое число.
-- NUMERIC(12,2) — точное число с двумя знаками после запятой.
-- DATE — дата.
-- BOOLEAN — TRUE или FALSE.
-- PRIMARY KEY — уникальный обязательный ключ.
-- NOT NULL — значение обязательно.
-- UNIQUE — значения не повторяются.
-- DEFAULT — значение по умолчанию.
-- CHECK — проверка условия.
-- REFERENCES — ссылка на другую таблицу.


-- Таблица товаров.

CREATE TABLE products (
    code VARCHAR(20) PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    price NUMERIC(12,2) NOT NULL CHECK (price >= 0)
);


-- Таблица позиций заказов.

CREATE TABLE order_items (
    order_number VARCHAR(20) NOT NULL,
    product_code VARCHAR(20) NOT NULL REFERENCES products(code),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    price NUMERIC(12,2) NOT NULL CHECK (price >= 0),
    PRIMARY KEY (order_number, product_code)
);
