from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import Session, select
from app.core.models import Order, Nomenclature, OrderItem
from app.orders.schemas import AddItemRequest
from app.core.database import get_db_session


router = APIRouter()


@router.post("/orders/add_item/")
async def add_item_to_order(request: AddItemRequest, session: AsyncSession = Depends(get_db_session)):
    # Проверка заказа
    order = await session.get(Order, request.order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Проверка номенклатуры
    nomenclature = await session.get(Nomenclature, request.nomenclature_id)
    if not nomenclature:
        raise HTTPException(status_code=404, detail="Nomenclature not found")
    if nomenclature.quantity < request.quantity:
        raise HTTPException(status_code=400, detail="Insufficient quantity in stock")

    # Проверка существующей позиции в заказе
    existing_item = await session.execute(
        select(OrderItem)
        .where(OrderItem.order_id == request.order_id)
        .where(OrderItem.nomenclature_id == request.nomenclature_id)
    )
    existing_item = existing_item.scalars().first()

    if existing_item:
        # Обновление количества
        if nomenclature.quantity < (existing_item.quantity + request.quantity):
            raise HTTPException(status_code=400, detail="Insufficient quantity in stock after adding to existing item")
        existing_item.quantity += request.quantity
        session.add(existing_item)
    else:
        # Создание новой позиции
        new_item = OrderItem(order_id=request.order_id, nomenclature_id=request.nomenclature_id, quantity=request.quantity)
        session.add(new_item)

    # Обновление остатка на складе
    nomenclature.quantity -= request.quantity
    session.add(nomenclature)

    await session.commit()
    await session.refresh(new_item if not existing_item else existing_item)
    return {"message": "Item added successfully", "item": new_item if not existing_item else existing_item}
