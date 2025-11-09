from datetime import datetime, timedelta
from flask import current_app, render_template
from flask_mail import Message
from app import mail, db
from app.models import Product, Sale, User

def send_email_notification(subject, content, recipient=None):
    try:
        recipient = recipient or current_app.config['OWNER_EMAIL']
        msg = Message(
            subject,
            sender=current_app.config.get('MAIL_USERNAME'),
            recipients=[recipient]
        )
        msg.html = content
        mail.send(msg)
        return True
    except Exception as e:
        current_app.logger.error(f"Failed to send email: {str(e)}")
        return False

def check_low_stock():
    low_stock_products = Product.query.filter(
        Product.quantity <= Product.low_stock_threshold
    ).all()

    if low_stock_products:
        product_names = [p.name for p in low_stock_products]
        message = f"Low stock alert: {', '.join(product_names)}"

        # Send email notification
        subject = "Low Stock Alert"
        content = f"^<p^>The following products are running low on stock:^</p^>^<ul^>"
        for product in low_stock_products:
            content += f"^<li^>{product.name}: {product.quantity} units remaining^</li^>"
        content += "^</ul^>"
        send_email_notification(subject, content)

        return True
    return False

def check_large_sale(sale):
    if sale.total_price >= current_app.config['LARGE_SALE_THRESHOLD']:
        message = f"Large sale alert: {sale.product.name} - UGX{sale.total_price:.2f}"

        # Send email notification
        subject = "Large Sale Alert"
        content = f"^<p^>A large sale has been recorded:^</p^>"
        content += f"^<p^>Product: {sale.product.name}^</p^>"
        content += f"^<p^>Quantity: {sale.quantity}^</p^>"
        content += f"^<p^>Total: UGX{sale.total_price:.2f}^</p^>"
        send_email_notification(subject, content)

        return True
    return False

def send_weekly_report():
    today = datetime.utcnow().date()
    week_ago = today - timedelta(days=7)

    # Get sales data for the past week
    weekly_sales = Sale.query.filter(
        Sale.date >= week_ago,
        Sale.date <= today
    ).all()

    total_sales = sum(s.total_price for s in weekly_sales)
    total_profit = sum(s.profit for s in weekly_sales)

    # Get low stock products
    low_stock_products = Product.query.filter(
        Product.quantity <= Product.low_stock_threshold
    ).all()

    # Send email report
    subject = "Weekly Sales Report"
    content = f"^<h2^>Weekly Sales Report ({week_ago} to {today}^)^</h2^>"
    content += f"^<p^>Total Sales: UGX{total_sales:.2f}^</p^>"
    content += f"^<p^>Total Profit: UGX{total_profit:.2f}^</p^>"

    if low_stock_products:
        content += "^<h3^>Low Stock Products:^</h3^>^<ul^>"
        for product in low_stock_products:
            content += f"^<li^>{product.name}: {product.quantity} units remaining^</li^>"
        content += "^</ul^>"

    send_email_notification(subject, content)
    return True

def get_sales_data(days=30):
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)

    sales = Sale.query.filter(
        Sale.date >= start_date,
        Sale.date <= end_date
    ).all()

    # Group sales by day
    daily_sales = {}
    for sale in sales:
        day = sale.date.date().strftime('%%Y-%%m-%%d')
        if day not in daily_sales:
            daily_sales[day] = {'sales': 0, 'profit': 0}
        daily_sales[day]['sales'] += sale.total_price
        daily_sales[day]['profit'] += sale.profit

    return daily_sales

def get_top_products(days=30, limit=5):
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)

    # Query to get top products by sales in the given period
    from sqlalchemy import func
    top_products = db.session.query(
        Product.id,
        Product.name,
        func.sum(Sale.quantity).label('total_quantity'),
        func.sum(Sale.total_price).label('total_sales')
    ).join(
        Sale, Product.id == Sale.product_id
    ).filter(
        Sale.date >= start_date,
        Sale.date <= end_date
    ).group_by(
        Product.id, Product.name
    ).order_by(
        func.sum(Sale.total_price).desc()
    ).limit(limit).all()

    return top_products
