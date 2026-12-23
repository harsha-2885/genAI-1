
from pydantic import BaseModel


class Item(BaseModel):

    title: str
    category: str
    price: float

    full: str
    summary: str

    weight: float

    prompt: str
    id: str
