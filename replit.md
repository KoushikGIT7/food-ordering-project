# Overview

FlavorExpress is a web-based food delivery application built with Flask that allows customers to browse restaurants, order food, and track their order history. The system includes an admin interface for restaurant and menu management, a shopping cart system with tax and discount calculations, and a complete order processing workflow.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Framework
- **Flask web application** with session-based cart management
- **File-based data storage** using JSON files for restaurants and orders
- **Dataclass models** for Restaurant, MenuItem, Order, and OrderLine entities
- **Template-based rendering** using Jinja2 for dynamic HTML generation

## Data Storage
- **JSON file persistence** stored in `/data` directory
- **restaurants.json** for restaurant and menu data
- **orders.json** for order history and transaction records
- **No database dependencies** - pure file-based approach for simplicity

## Frontend Architecture
- **Bootstrap 5** for responsive UI components and styling
- **Font Awesome** for consistent iconography
- **Custom CSS** with CSS variables for theme customization
- **Vanilla JavaScript** for cart interactions and form enhancements
- **Server-side rendering** with Flask templates

## Business Logic
- **Shopping cart system** with session storage
- **Dynamic pricing calculations** including configurable tax rates (5%) and volume discounts (10% off orders ≥₹500)
- **Order processing workflow** from cart to checkout to order confirmation
- **Search functionality** across restaurants and menu items

## Admin Interface
- **Restaurant management** for adding new restaurant partners
- **Menu item management** for updating restaurant offerings
- **Search and browse capabilities** for administrative oversight

## Security & Session Management
- **Flask sessions** for cart persistence across requests
- **Form-based interactions** with CSRF protection through Flask's built-in mechanisms
- **Input validation** for order data and admin operations

# External Dependencies

## Frontend Libraries
- **Bootstrap 5.3.0** via CDN for UI framework
- **Font Awesome 6.0.0** via CDN for icons
- **Pixabay images** for placeholder restaurant and food imagery

## Python Packages
- **Flask** for web framework and routing
- **Standard library modules** (json, os, datetime, uuid, logging) for core functionality
- **No external databases** or additional Python dependencies required

## Development Tools
- **Static file serving** through Flask for CSS and JavaScript assets
- **Template inheritance** using Jinja2 base templates
- **Environment variables** for configuration (SESSION_SECRET)