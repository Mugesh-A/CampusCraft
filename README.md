# CampusCraft

A Django-based marketplace platform for college students to buy, sell, rent, and exchange items within their campus community.

## Features

- **Role-Based Access Control (RBAC)**: Student, Teacher, and Admin roles with different permissions
- **College Email Verification**: Validates email format (YYDEPTCNR@karpagamtech.ac.in)
- **Item Listings (CRUD)**: Full create, read, update, delete functionality for items
- **Transactions & Encryption**: Secure transaction records with encrypted sensitive data
- **Real-Time Inventory**: AJAX-powered DataTables for dynamic inventory display
- **Search & Filter**: Live search and filtering with jQuery/AJAX
- **User Profiles & Dashboards**: Role-specific dashboards for different user types
- **Mock Payment System**: Simulated checkout process
- **Sustainability Tagging**: Eco-friendly tags for items
- **Bootstrap UI**: Responsive, modern interface

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd campuscraft
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run migrations:
```bash
python manage.py migrate
```

5. Create superuser:
```bash
python manage.py createsuperuser
```

6. Set up user groups and permissions:
```bash
python manage.py setup_groups
```

7. Run the development server:
```bash
python manage.py runserver
```

## Configuration

Create a `.env` file in the project root for environment variables:

```
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

For production, set:
- `DEBUG=False`
- Configure proper `ALLOWED_HOSTS`
- Set up database (PostgreSQL recommended)
- Configure email backend for email verification
- Set up static file serving (WhiteNoise or CDN)

## Deployment

### Heroku

1. Install Heroku CLI and login
2. Create a Heroku app:
```bash
heroku create your-app-name
```

3. Set environment variables:
```bash
heroku config:set SECRET_KEY=your-secret-key
heroku config:set DEBUG=False
```

4. Deploy:
```bash
git push heroku main
```

5. Run migrations:
```bash
heroku run python manage.py migrate
heroku run python manage.py setup_groups
```

### DigitalOcean App Platform

Follow the [DigitalOcean Django deployment guide](https://www.digitalocean.com/community/tutorials/how-to-deploy-django-to-app-platform).

## User Roles

- **Student**: Can browse, post, and manage their own listings; view/search inventory
- **Teacher**: Same as Student, with additional privileges (e.g., featured items)
- **Admin**: Full access to all data via Django admin panel

## Models

- `User`: Django's default user model
- `Profile`: Extended user profile with college-specific information
- `Category`: Item categories
- `SustainabilityTag`: Eco-friendly tags
- `Item`: Posted items for sale/rent/exchange
- `Transaction`: Purchase/rental transaction records

## License

This project is for educational purposes.

