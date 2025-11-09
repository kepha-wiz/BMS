# Business Management System (BMS)

A comprehensive Flask-based Business Management System for retail stores.

## Features

- **Authentication & Roles**: Owner and Manager roles with different permissions
- **Stock Management**: Add, update, and delete products with automatic stock tracking
- **Sales Management**: Record sales with automatic stock updates and profit calculation
- **Profit Calculation**: Automatic profit calculation based on COGS
- **Notifications**: Email notifications for low stock and large sales
- **Mobile Dashboard**: Responsive dashboard optimized for mobile devices
- **Reports**: Generate detailed sales and profit reports

## Quick Start

1. Run the setup script:
   ```
   setup.bat
   ```

2. Activate the virtual environment:
   ```
   venv\Scripts\activate.bat
   ```

3. Run the application:
   ```
   python run.py
   ```

4. Open your browser and go to http://127.0.0.1:5000

5. Login with:
   - Username: owner
   - Password: password

## Configuration

Edit the `.env` file to configure:
- Database settings
- Email notification settings
- Twilio settings (for SMS notifications)

## Project Structure

```
bms\
ÃÄÄ app\
³   ÃÄÄ __init__.py
³   ÃÄÄ models.py
³   ÃÄÄ routes.py
³   ÃÄÄ forms.py
³   ÃÄÄ utils.py
³   ÃÄÄ static\
³   ³   ÃÄÄ css\
³   ³   ³   ÀÄÄ style.css
³   ³   ÀÄÄ js\
³   ³       ÀÄÄ dashboard.js
³   ÀÄÄ templates\
³       ÃÄÄ base.html
³       ÃÄÄ login.html
³       ÃÄÄ dashboard.html
³       ÃÄÄ stock.html
³       ÃÄÄ add_product.html
³       ÃÄÄ edit_product.html
³       ÃÄÄ sales.html
³       ÃÄÄ record_sale.html
³       ÃÄÄ reports.html
³       ÃÄÄ owner_dashboard.html
³       ÀÄÄ register.html
ÃÄÄ migrations\
ÃÄÄ venv\
ÃÄÄ config.py
ÃÄÄ create_owner.py
ÃÄÄ run.py
ÃÄÄ setup.bat
ÃÄÄ requirements.txt
ÃÄÄ .env
ÀÄÄ README.md
```

## Usage

### For Store Managers:
- View dashboard with sales and stock information
- Manage stock levels
- Record sales
- View sales reports

### For Store Owners:
- All manager permissions
- Access to owner dashboard with advanced analytics
- Add/remove users
- Configure notification settings
- View detailed profit reports

## Optional Enhancements

The system is designed to support the following optional enhancements:
- Customer Management
- Advanced Analytics with AI/ML
- Multi-location Support
