import os
import logging
from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from datetime import datetime
from uuid import uuid4
from models import Restaurant, MenuItem, Order, OrderLine
from utils import (
    ensure_data_files, get_restaurants, save_restaurants, get_orders, save_orders,
    money, TAX_RATE, DISCOUNT_THRESHOLD, DISCOUNT_RATE
)

# Configure logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "your-secret-key-here")

# Initialize data files
ensure_data_files()

@app.route('/')
def index():
    """Homepage showing all restaurants"""
    restaurants = get_restaurants()
    return render_template('index.html', restaurants=restaurants)

@app.route('/restaurant/<restaurant_id>')
def restaurant_menu(restaurant_id):
    """Show menu for a specific restaurant"""
    restaurants = get_restaurants()
    restaurant = next((r for r in restaurants if r.id == restaurant_id), None)
    if not restaurant:
        flash('Restaurant not found', 'error')
        return redirect(url_for('index'))
    return render_template('menu.html', restaurant=restaurant)

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    """Add item to cart"""
    restaurant_id = request.form.get('restaurant_id')
    item_id = request.form.get('item_id')
    quantity = int(request.form.get('quantity', 1))
    
    # Find the restaurant and menu item
    restaurants = get_restaurants()
    restaurant = next((r for r in restaurants if r.id == restaurant_id), None)
    if not restaurant:
        flash('Restaurant not found', 'error')
        return redirect(url_for('index'))
    
    menu_item = next((item for item in restaurant.menu if item.id == item_id), None)
    if not menu_item:
        flash('Menu item not found', 'error')
        return redirect(url_for('restaurant_menu', restaurant_id=restaurant_id))
    
    # Initialize cart if not exists
    if 'cart' not in session:
        session['cart'] = {}
        session['cart_restaurant'] = None
    
    # Check if adding from different restaurant
    if session['cart_restaurant'] and session['cart_restaurant'] != restaurant_id:
        flash('You can only order from one restaurant at a time. Your cart has been cleared.', 'warning')
        session['cart'] = {}
    
    session['cart_restaurant'] = restaurant_id
    session['cart_restaurant_name'] = restaurant.name
    
    # Add to cart
    if item_id in session['cart']:
        session['cart'][item_id]['quantity'] += quantity
    else:
        session['cart'][item_id] = {
            'name': menu_item.name,
            'price': menu_item.price,
            'quantity': quantity
        }
    
    session.modified = True
    flash(f'Added {quantity} × {menu_item.name} to cart', 'success')
    return redirect(url_for('restaurant_menu', restaurant_id=restaurant_id))

@app.route('/cart')
def view_cart():
    """View cart contents"""
    cart = session.get('cart', {})
    restaurant_name = session.get('cart_restaurant_name', '')
    
    # Calculate totals
    subtotal = sum(item['price'] * item['quantity'] for item in cart.values())
    discount = (subtotal * DISCOUNT_RATE) if subtotal >= DISCOUNT_THRESHOLD else 0.0
    taxable = subtotal - discount
    tax = taxable * TAX_RATE
    total = taxable + tax
    
    return render_template('cart.html', 
                         cart=cart, 
                         restaurant_name=restaurant_name,
                         subtotal=subtotal,
                         discount=discount,
                         tax=tax,
                         total=total,
                         discount_threshold=DISCOUNT_THRESHOLD,
                         discount_rate=DISCOUNT_RATE,
                         tax_rate=TAX_RATE)

@app.route('/update_cart', methods=['POST'])
def update_cart():
    """Update item quantity in cart"""
    item_id = request.form.get('item_id')
    quantity = int(request.form.get('quantity', 0))
    
    if 'cart' in session and item_id in session['cart']:
        if quantity > 0:
            session['cart'][item_id]['quantity'] = quantity
        else:
            del session['cart'][item_id]
        session.modified = True
        flash('Cart updated', 'success')
    
    return redirect(url_for('view_cart'))

@app.route('/remove_from_cart/<item_id>')
def remove_from_cart(item_id):
    """Remove item from cart"""
    if 'cart' in session and item_id in session['cart']:
        item_name = session['cart'][item_id]['name']
        del session['cart'][item_id]
        session.modified = True
        flash(f'Removed {item_name} from cart', 'success')
    
    return redirect(url_for('view_cart'))

@app.route('/checkout')
def checkout():
    """Checkout page"""
    cart = session.get('cart', {})
    if not cart:
        flash('Your cart is empty', 'error')
        return redirect(url_for('index'))
    
    restaurant_name = session.get('cart_restaurant_name', '')
    
    # Calculate totals
    subtotal = sum(item['price'] * item['quantity'] for item in cart.values())
    discount = (subtotal * DISCOUNT_RATE) if subtotal >= DISCOUNT_THRESHOLD else 0.0
    taxable = subtotal - discount
    tax = taxable * TAX_RATE
    total = taxable + tax
    
    return render_template('checkout.html',
                         cart=cart,
                         restaurant_name=restaurant_name,
                         subtotal=subtotal,
                         discount=discount,
                         tax=tax,
                         total=total,
                         discount_threshold=DISCOUNT_THRESHOLD,
                         discount_rate=DISCOUNT_RATE,
                         tax_rate=TAX_RATE)

@app.route('/place_order', methods=['POST'])
def place_order():
    """Place the order"""
    cart = session.get('cart', {})
    if not cart:
        flash('Your cart is empty', 'error')
        return redirect(url_for('index'))
    
    restaurant_id = session.get('cart_restaurant', '')
    restaurant_name = session.get('cart_restaurant_name', '')
    
    # Calculate totals
    subtotal = round(sum(item['price'] * item['quantity'] for item in cart.values()), 2)
    discount = round(subtotal * DISCOUNT_RATE, 2) if subtotal >= DISCOUNT_THRESHOLD else 0.0
    taxable = subtotal - discount
    tax = round(taxable * TAX_RATE, 2)
    total = round(taxable + tax, 2)
    
    # Create order lines
    lines = []
    for item_id, item in cart.items():
        line_total = round(item['price'] * item['quantity'], 2)
        lines.append(OrderLine(
            item_id=item_id,
            name=item['name'],
            unit_price=item['price'],
            quantity=item['quantity'],
            line_total=line_total
        ))
    
    # Create order
    order = Order(
        id=str(uuid4()),
        restaurant_id=restaurant_id,
        restaurant_name=restaurant_name,
        timestamp=datetime.now().isoformat(timespec='seconds'),
        lines=lines,
        subtotal=subtotal,
        discount=discount,
        tax=tax,
        total=total
    )
    
    # Save order
    orders = get_orders()
    orders.append(order)
    save_orders(orders)
    
    # Clear cart
    session.pop('cart', None)
    session.pop('cart_restaurant', None)
    session.pop('cart_restaurant_name', None)
    session.modified = True
    
    flash(f'Order placed successfully! Order ID: {order.id[:8]}', 'success')
    return redirect(url_for('order_detail', order_id=order.id))

@app.route('/orders')
def order_history():
    """View order history"""
    orders = get_orders()
    return render_template('order_history.html', orders=orders)

@app.route('/order/<order_id>')
def order_detail(order_id):
    """View order details"""
    orders = get_orders()
    order = next((o for o in orders if o.id == order_id), None)
    if not order:
        flash('Order not found', 'error')
        return redirect(url_for('order_history'))
    return render_template('order_detail.html', order=order)

@app.route('/search')
def search():
    """Search restaurants and menu items"""
    query = request.args.get('q', '').strip().lower()
    if not query:
        return redirect(url_for('index'))
    
    restaurants = get_restaurants()
    
    # Search restaurants
    matching_restaurants = [r for r in restaurants if query in r.name.lower()]
    
    # Search menu items
    matching_items = []
    for r in restaurants:
        for item in r.menu:
            if query in item.name.lower():
                matching_items.append({
                    'item': item,
                    'restaurant': r
                })
    
    return render_template('restaurants.html', 
                         matching_restaurants=matching_restaurants,
                         matching_items=matching_items,
                         query=query)

# Admin routes
@app.route('/admin')
def admin_index():
    """Admin dashboard"""
    restaurants = get_restaurants()
    return render_template('admin/index.html', restaurants=restaurants)

@app.route('/admin/add_restaurant', methods=['GET', 'POST'])
def admin_add_restaurant():
    """Add new restaurant"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        if not name:
            flash('Restaurant name is required', 'error')
            return render_template('admin/add_restaurant.html')
        
        restaurants = get_restaurants()
        if any(r.name.lower() == name.lower() for r in restaurants):
            flash('A restaurant with this name already exists', 'error')
            return render_template('admin/add_restaurant.html')
        
        new_restaurant = Restaurant(id=str(uuid4()), name=name, menu=[])
        restaurants.append(new_restaurant)
        save_restaurants(restaurants)
        
        flash(f'Restaurant "{name}" added successfully', 'success')
        return redirect(url_for('admin_index'))
    
    return render_template('admin/add_restaurant.html')

@app.route('/admin/add_menu_item', methods=['GET', 'POST'])
def admin_add_menu_item():
    """Add menu item to restaurant"""
    restaurants = get_restaurants()
    
    if request.method == 'POST':
        restaurant_id = request.form.get('restaurant_id')
        name = request.form.get('name', '').strip()
        try:
            price = float(request.form.get('price', 0))
        except ValueError:
            price = 0
        
        if not name:
            flash('Item name is required', 'error')
            return render_template('admin/add_menu_item.html', restaurants=restaurants)
        
        if price <= 0:
            flash('Price must be greater than 0', 'error')
            return render_template('admin/add_menu_item.html', restaurants=restaurants)
        
        # Find restaurant
        restaurant = next((r for r in restaurants if r.id == restaurant_id), None)
        if not restaurant:
            flash('Restaurant not found', 'error')
            return render_template('admin/add_menu_item.html', restaurants=restaurants)
        
        # Check for duplicate item name
        if any(item.name.lower() == name.lower() for item in restaurant.menu):
            flash('This item already exists in the menu', 'error')
            return render_template('admin/add_menu_item.html', restaurants=restaurants)
        
        # Add menu item
        new_item = MenuItem(id=str(uuid4()), name=name, price=price)
        restaurant.menu.append(new_item)
        save_restaurants(restaurants)
        
        flash(f'Menu item "{name}" added to {restaurant.name}', 'success')
        return redirect(url_for('admin_index'))
    
    return render_template('admin/add_menu_item.html', restaurants=restaurants)

@app.route('/admin/search')
def admin_search():
    """Admin search functionality"""
    return render_template('admin/search.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
