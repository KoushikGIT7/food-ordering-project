"""
Data models for FlavorExpress food delivery system
"""
from dataclasses import dataclass, asdict
from typing import List

@dataclass
class MenuItem:
    id: str
    name: str
    price: float

@dataclass
class Restaurant:
    id: str
    name: str
    menu: List[MenuItem]

@dataclass
class OrderLine:
    item_id: str
    name: str
    unit_price: float
    quantity: int
    line_total: float

@dataclass
class Order:
    id: str
    restaurant_id: str
    restaurant_name: str
    timestamp: str  # ISO format
    lines: List[OrderLine]
    subtotal: float
    discount: float
    tax: float
    total: float
