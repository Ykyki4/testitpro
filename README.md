## Стек технологий

- **FastAPI** — фреймворк для создания веб-API.
- **SQLModel** — библиотека для работы с БД, объединяющая SQLAlchemy и Pydantic.
- **Alembic** — инструмент для миграций БД.
- **PostgreSQL** — реляционная СУБД.
- **Docker / docker-compose** — контейнеризация и оркестрация.

## Схема Базы Данных

### Сущности

1. **`category`** — категории номенклатуры (дерево).
    - `id`: int (PK)
    - `name`: varchar(255)
    - `parent_id`: int (FK -> `category.id`, NULLABLE)
2. **`nomenclature`** — товары.
    - `id`: int (PK)
    - `name`: varchar(255)
    - `quantity`: int
    - `price`: decimal(10, 2)
    - `category_id`: int (FK -> `category.id`)
3. **`customer`** — клиенты.
    - `id`: int (PK)
    - `name`: varchar(255)
    - `address`: text
4. **`order`** — заказы.
    - `id`: int (PK)
    - `customer_id`: int (FK -> `customer.id`)
    - `created_at`: timestamp
5. **`orderitem`** — позиции заказа.
    - `id`: int (PK)
    - `order_id`: int (FK -> `order.id`)
    - `nomenclature_id`: int (FK -> `nomenclature.id`)
    - `quantity`: int
    - **Ограничение**: `(order_id, nomenclature_id)` — уникальный ключ.

### Диаграмма связей (описание)

- `category` может ссылаться сама на себя (самоссылка) для построения дерева.
- `nomenclature` принадлежит одной `category`.
- `order` принадлежит одному `customer`.
- `orderitem` ссылается на `order` и `nomenclature`.

## SQL Запросы

### 2.1. Сумма товаров по клиентам

```sql
SELECT
    c.name AS customer_name,
    SUM(oi.quantity * n.price) AS total_amount
FROM
    customer c
    JOIN "order" o ON c.id = o.customer_id
    JOIN orderitem oi ON o.id = oi.order_id
    JOIN nomenclature n ON oi.nomenclature_id = n.id
GROUP BY
    c.id, c.name;
```

### 2.2. Количество дочерних элементов первого уровня для корневых категорий

```sql
SELECT
    parent.name AS parent_category,
    COUNT(child.id) AS child_count
FROM
    category parent
    LEFT JOIN category child ON parent.id = child.parent_id
WHERE
    parent.parent_id IS NULL
GROUP BY
    parent.id, parent.name;
```

### 2.3.1. Топ-5 самых покупаемых товаров за последний месяц

```sql
SELECT
    n.name AS product_name,
    root_cat.name AS category_level_1,
    SUM(oi.quantity) AS total_sold_quantity
FROM
    orderitem oi
    JOIN nomenclature n ON oi.nomenclature_id = n.id
    JOIN "order" o ON oi.order_id = o.id
    JOIN category cat ON n.category_id = cat.id
    JOIN (
        WITH RECURSIVE category_hierarchy AS (
            SELECT id, name, parent_id, id AS root_id
            FROM category
            WHERE parent_id IS NULL
            UNION ALL
            SELECT c.id, c.name, c.parent_id, ch.root_id
            FROM category c
            JOIN category_hierarchy ch ON c.parent_id = ch.id
        )
        SELECT id, name, root_id
        FROM category_hierarchy
    ) cat_with_root ON cat.id = cat_with_root.id
    JOIN category root_cat ON cat_with_root.root_id = root_cat.id
WHERE
    o.created_at::TIMESTAMP >= date_trunc('month', CURRENT_TIMESTAMP - INTERVAL '1 month')
    AND o.created_at::TIMESTAMP < date_trunc('month', CURRENT_TIMESTAMP)
GROUP BY
    n.id, n.name, root_cat.id, root_cat.name
ORDER BY
    total_sold_quantity DESC
LIMIT 5;
```

### 2.3.2. Оптимизация

- **Индексы**: `CREATE INDEX idx_order_created_at ON "order" (created_at)`, `CREATE INDEX idx_order_item_nomenclature ON order_item (nomenclature_id)`, `CREATE INDEX idx_category_parent ON category (parent_id)`.
- **Предварительные агрегации**: Рассмотреть создание таблицы `monthly_sales_summary`.
- **Материализованные представления**: Для часто запрашиваемых отчетов.

## API Сервис

### `POST /orders/add_item/`

**Назначение**: Добавить товар в существующий заказ. Если товар уже есть в заказе, увеличивает его количество.

**Тело запроса (JSON)**:

```json
{
  "order_id": 1,
  "nomenclature_id": 2,
  "quantity": 5
}
```

**Ответ (200 OK)**:

```json
{
  "message": "Item added successfully",
  "item": {
    "id": 1,
    "order_id": 1,
    "nomenclature_id": 2,
    "quantity": 5
  }
}
```

**Ошибки**:

- `404 Not Found`: Заказ или номенклатура не найдены.
- `400 Bad Request`: Недостаточно товара на складе.

## Запуск проекта

### Требования

- Docker
- Docker Compose

### Установка и запуск

1. Клонируйте репозиторий.
2. Убедитесь, что файлы `Dockerfile` и `docker-compose.yml` находятся в корне проекта.
3. Выполните команду:

   ```bash
   docker-compose up --build
   ```

4. Приложение будет доступно по адресу `http://localhost:8000`.
5. Документация API: `http://localhost:8000/docs`.

> **Примечание**: Не забудьте выполнить миграции Alembic для создания таблиц в БД. Это можно сделать вручную или автоматически при запуске приложения (см. `app/main.py`).

## Тестовые данные

Для заполнения БД тестовыми данными можно использовать скрипт `populate_db.sql` (или `populate_db.py`). См. файлы в репозитории.
