# CampusCraft Quick Start Guide

## Initial Setup

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set Up Environment Variables**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

3. **Run Migrations**
   ```bash
   python manage.py migrate
   ```

4. **Create Superuser**
   ```bash
   python manage.py createsuperuser
   ```

5. **Set Up Groups and Sample Data**
   ```bash
   python manage.py setup_groups
   # OR use the setup script:
   python setup.py
   ```

6. **Run Development Server**
   ```bash
   python manage.py runserver
   ```

7. **Access the Application**
   - Home: http://127.0.0.1:8000/
   - Admin: http://127.0.0.1:8000/admin/

## Creating Test Users

### Create a Student User
1. Go to http://127.0.0.1:8000/signup/
2. Use a college email format: `22ecb08@karpagamtech.ac.in`
3. Fill in all required fields
4. User will be automatically assigned to "Student" group

### Create a Teacher User
1. Sign up as above
2. Go to Django admin: http://127.0.0.1:8000/admin/
3. Navigate to Users → Select the user
4. Add user to "Teacher" group

### Create an Admin User
1. Use `python manage.py createsuperuser` OR
2. In Django admin, add user to "Admin" group and set `is_staff=True`

## Features Overview

### For Students
- Browse and search items
- Post items for sale/rent/exchange
- Manage own listings
- View transactions
- Update profile

### For Teachers
- All Student capabilities
- Can edit items (for featured items feature)
- Teacher-specific dashboard

### For Admins
- Full access to all data
- Admin panel access
- Global statistics dashboard
- Can manage all users and listings

## Important Notes

1. **Email Validation**: Registration requires college email format: `YYDEPTCNR@karpagamtech.ac.in`
   - YY: Year (e.g., 22)
   - DEPT: Department (ec, ee, cs, me)
   - C: Class (a or b)
   - NR: Roll number (e.g., 08)

2. **DataTables**: The real-time inventory feature uses `django-ajax-datatable`. If you encounter issues:
   - The system will fall back to a regular list view
   - Ensure the package is installed: `pip install django-ajax-datatable`

3. **Encryption**: Transaction payment details are encrypted using `django-cryptography`

4. **Static Files**: In production, configure WhiteNoise or use a CDN for static files

## Troubleshooting

### Migration Issues
```bash
python manage.py makemigrations
python manage.py migrate
```

### Static Files Not Loading
```bash
python manage.py collectstatic
```

### Groups Not Created
```bash
python manage.py setup_groups
```

### Database Reset (Development Only)
```bash
rm db.sqlite3
python manage.py migrate
python manage.py setup_groups
python manage.py createsuperuser
```

## Next Steps

1. Create categories and sustainability tags via admin panel
2. Post some sample items
3. Test the search and filter functionality
4. Test the checkout/mock payment process
5. Explore role-based dashboards

For production deployment, see the main README.md file.

