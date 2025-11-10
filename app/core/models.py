from decimal import Decimal
from datetime import datetime

from sqlmodel import SQLModel, Field, Relationship, UniqueConstraint
from typing import Optional, List


class Category(SQLModel, table=True):
    id: int = Field(primary_key=True, index=True)
    name: str = Field(max_length=255)
    parent_id: Optional[int] = Field(default=None, foreign_key="category.id")
    parent: Optional["Category"] = Relationship(
        back_populates="children",
        sa_relationship_kwargs={
            "lazy": "selectin", 
            "remote_side": "Category.id",
        },
    )
    children: List["Category"] = Relationship(
        back_populates="parent",
        sa_relationship_kwargs={
            "lazy": "selectin",
            "uselist": True,
        },
    )
    nomenclatures: List["Nomenclature"] = Relationship(back_populates="category", sa_relationship_kwargs={"lazy": "selectin"},)


class Nomenclature(SQLModel, table=True):
    id: int = Field(primary_key=True, index=True)
    name: str = Field(max_length=255)
    quantity: int = Field(default=0)
    price: Decimal = Field(decimal_places=2)
    category_id: int = Field(foreign_key="category.id")
    category: Category = Relationship(back_populates="nomenclatures", sa_relationship_kwargs={'lazy': 'selectin'})
    order_items: List["OrderItem"] = Relationship(back_populates="nomenclature", sa_relationship_kwargs={"lazy": "selectin"},)


class Customer(SQLModel, table=True):
    id: int = Field(primary_key=True, index=True)
    name: str = Field(max_length=255)
    address: Optional[str] = None


class Order(SQLModel, table=True):
    id: int = Field(primary_key=True, index=True)
    customer_id: int = Field(foreign_key="customer.id")
    created_at: Optional[str] = Field(default_factory=datetime.now)
    customer: Customer = Relationship(sa_relationship_kwargs={'lazy': 'selectin'})
    items: List["OrderItem"] = Relationship(back_populates="order", sa_relationship_kwargs={"lazy": "selectin"},)


class OrderItem(SQLModel, table=True):
    id: int = Field(primary_key=True, index=True)
    order_id: int = Field(foreign_key="order.id")
    nomenclature_id: int = Field(foreign_key="nomenclature.id")
    quantity: int
    order: Order = Relationship(back_populates="items", sa_relationship_kwargs={'lazy': 'selectin'})
    nomenclature: Nomenclature = Relationship(back_populates="order_items", sa_relationship_kwargs={'lazy': 'selectin'})
    __table_args__ = (UniqueConstraint("order_id", "nomenclature_id", name="order_id_nomenclature_id_constraint"),)
