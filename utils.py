"""
Utility functions for FlavorExpress food delivery system
"""
import json
import os
from typing import List, Any
from models import Restaurant, MenuItem, Order, OrderLine
from dataclasses import asdict

# Configuration
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')
RESTAURANTS_FILE = os.path.join(DATA_DIR, 'restaurants.json')
ORDERS_FILE = os.path.join(DATA_DIR, 'orders.json')

# Pricing configuration
TAX_RATE = 0.05  # 5% tax
DISCOUNT_THRESHOLD = 500.0  # discount applies when subtotal >= this amount
DISCOUNT_RATE = 0.10  # 10% off when threshold is met
CURRENCY = '₹'  # Currency symbol

def ensure_data_files() -> None:
    """Ensure data directory and files exist"""
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(RESTAURANTS_FILE):
        save_json(RESTAURANTS_FILE, [])
    if not os.path.exists(ORDERS_FILE):
        save_json(ORDERS_FILE, [])

def load_json(path: str, default: Any) -> Any:
    """Load JSON data from file"""
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default

def save_json(path: str, data: Any) -> None:
    """Save data to JSON file"""
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def money(x: float) -> str:
    """Format currency"""
    return f"{CURRENCY}{x:,.2f}"

def get_restaurants() -> List[Restaurant]:
    """Load restaurants from JSON file"""
    raw = load_json(RESTAURANTS_FILE, [])
    restaurants: List[Restaurant] = []
    for r in raw:
        menu = [MenuItem(**mi) for mi in r.get('menu', [])]
        restaurants.append(Restaurant(id=r['id'], name=r['name'], menu=menu))
    return restaurants

def save_restaurants(restaurants: List[Restaurant]) -> None:
    """Save restaurants to JSON file"""
    raw = []
    for r in restaurants:
        raw.append({
            'id': r.id,
            'name': r.name,
            'menu': [asdict(mi) for mi in r.menu],
        })
    save_json(RESTAURANTS_FILE, raw)

def get_orders() -> List[Order]:
    """Load orders from JSON file"""
    raw = load_json(ORDERS_FILE, [])
    orders: List[Order] = []
    for o in raw:
        lines = [OrderLine(**ol) for ol in o.get('lines', [])]
        orders.append(Order(
            id=o['id'],
            restaurant_id=o['restaurant_id'],
            restaurant_name=o['restaurant_name'],
            timestamp=o['timestamp'],
            lines=lines,
            subtotal=o['subtotal'],
            discount=o['discount'],
            tax=o['tax'],
            total=o['total']
        ))
    return orders

def save_orders(orders: List[Order]) -> None:
    """Save orders to JSON file"""
    raw = []
    for o in orders:
        raw.append({
            'id': o.id,
            'restaurant_id': o.restaurant_id,
            'restaurant_name': o.restaurant_name,
            'timestamp': o.timestamp,
            'lines': [asdict(ol) for ol in o.lines],
            'subtotal': o.subtotal,
            'discount': o.discount,
            'tax': o.tax,
            'total': o.total,
        })
    save_json(ORDERS_FILE, raw)
