from pydantic import BaseModel


class AddItemRequest(BaseModel):
    order_id: int
    nomenclature_id: int
    quantity: int