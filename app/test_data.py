import asyncio
import random
from sqlmodel import SQLModel, Session, select
from sqlalchemy import create_engine
from datetime import datetime, timedelta
from app.core.models import Category, Nomenclature, Customer, Order, OrderItem

DATABASE_URL = "postgresql+asyncpg://user:password@localhost:5432/mydb"

SYNC_DATABASE_URL = DATABASE_URL.replace("postgresql+asyncpg://", "postgresql://")
sync_engine = create_engine(SYNC_DATABASE_URL)

def populate():
    print("Начинаю заполнение БД тестовыми данными...")

    with Session(sync_engine) as session:
        # 1. Создаем категории (дерево)
        categories_data = [
            # Уровень 0
            {"name": "Электроника", "parent_id": None},
            {"name": "Одежда", "parent_id": None},
            {"name": "Книги", "parent_id": None},
            # Уровень 1 под "Электроника"
            {"name": "Смартфоны", "parent_id": 1},
            {"name": "Ноутбуки", "parent_id": 1},
            # Уровень 1 под "Одежда"
            {"name": "Мужская", "parent_id": 2},
            {"name": "Женская", "parent_id": 2},
            # Уровень 2 под "Смартфоны"
            {"name": "Android", "parent_id": 4},
            {"name": "iOS", "parent_id": 4},
            # Уровень 2 под "Ноутбуки"
            {"name": "Игровые", "parent_id": 5},
            {"name": "Ультрабуки", "parent_id": 5},
        ]

        for cat_data in categories_data:
            category = Category(name=cat_data["name"], parent_id=cat_data["parent_id"])
            session.add(category)
        session.commit()
        print("Категории созданы.")

        # 2. Создаем номенклатуру
        nomenclatures_data = [
            # Смартфоны
            {"name": "Samsung Galaxy S24", "quantity": 50, "price": 800.00, "category_id": 4},
            {"name": "iPhone 15", "quantity": 30, "price": 999.00, "category_id": 4},
            {"name": "Google Pixel 8", "quantity": 25, "price": 700.00, "category_id": 4},
            # Ноутбуки
            {"name": "ASUS ROG Zephyrus", "quantity": 15, "price": 1500.00, "category_id": 5},
            {"name": "MacBook Air M2", "quantity": 20, "price": 1200.00, "category_id": 5},
            # Одежда
            {"name": "Футболка мужская", "quantity": 200, "price": 15.00, "category_id": 6},
            {"name": "Платье женское", "quantity": 100, "price": 45.00, "category_id": 7},
            {"name": "Джинсы мужские", "quantity": 80, "price": 50.00, "category_id": 6},
            {"name": "Куртка женская", "quantity": 60, "price": 80.00, "category_id": 7},
            # Книги
            {"name": "Война и Мир", "quantity": 100, "price": 12.00, "category_id": 3},
            {"name": "Гарри Поттер", "quantity": 150, "price": 10.00, "category_id": 3},
        ]

        for nom_data in nomenclatures_data:
            nomenclature = Nomenclature(
                name=nom_data["name"],
                quantity=nom_data["quantity"],
                price=nom_data["price"],
                category_id=nom_data["category_id"]
            )
            session.add(nomenclature)
        session.commit()
        print("Номенклатура создана.")

        # 3. Создаем клиентов
        customers_data = [
            {"name": "ООО 'ТехноСнаб'", "address": "г. Москва, ул. Техническая, д. 1"},
            {"name": "ИП Петров П.П.", "address": "г. Санкт-Петербург, пр. Мира, д. 10"},
            {"name": "Книжный магазин 'Читай-город'", "address": "г. Новосибирск, пл. Ленина, д. 5"},
            {"name": "Мода-Хаус", "address": "г. Екатеринбург, ул. Модная, д. 22"},
        ]

        for cust_data in customers_data:
            customer = Customer(name=cust_data["name"], address=cust_data["address"])
            session.add(customer)
        session.commit()
        print("Клиенты созданы.")

        # 4. Создаем заказы и позиции заказов
        # Генерируем заказы за последние 2 месяца
        start_date = datetime.now() - timedelta(days=60)
        end_date = datetime.now()

        for i in range(20):  # Создадим 20 заказов
            customer_id = random.choice([1, 2, 3, 4])
            created_at = start_date + timedelta(days=random.randint(0, 60), hours=random.randint(0, 23), minutes=random.randint(0, 59))
            order = Order(customer_id=customer_id, created_at=created_at)
            session.add(order)
            session.flush()  # Чтобы получить ID заказа

            # Добавим 1-5 позиций в каждый заказ
            num_items = random.randint(1, 5)
            available_nomenclatures = session.exec(select(Nomenclature.id)).all()
            for _ in range(num_items):
                nomenclature_id = random.choice(available_nomenclatures)
                # Проверим, что товар есть в наличии
                nom = session.get(Nomenclature, nomenclature_id)
                if not nom or nom.quantity == 0:
                    continue
                quantity = random.randint(1, min(10, nom.quantity)) # Не больше 10 или доступного количества
                if session.exec(select(OrderItem).where(OrderItem.order_id == order.id, OrderItem.nomenclature_id == nom.id)).one_or_none():
                    continue
                order_item = OrderItem(order_id=order.id, nomenclature_id=nomenclature_id, quantity=quantity)
                session.add(order_item)

                # Обновим количество на складе
                nom.quantity -= quantity
                session.add(nom)

        session.commit()
        print("Заказы и позиции заказов созданы.")

    print("Заполнение БД завершено.")

if __name__ == "__main__":
    populate()