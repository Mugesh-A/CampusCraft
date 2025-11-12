"""
Setup script for CampusCraft Django project.
Run this after initial migrations to set up groups and create sample data.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'campuscraft.settings')
django.setup()

from django.contrib.auth.models import Group, Permission, User
from django.contrib.contenttypes.models import ContentType
from core.models import Item, Transaction, Category, SustainabilityTag, Profile

def setup_groups():
    """Create user groups and assign permissions."""
    print("Setting up user groups...")
    
    # Get content types
    item_ct = ContentType.objects.get_for_model(Item)
    transaction_ct = ContentType.objects.get_for_model(Transaction)
    
    # Get permissions
    item_perms = Permission.objects.filter(content_type=item_ct)
    transaction_perms = Permission.objects.filter(content_type=transaction_ct)
    
    # Create Student group
    student_group, created = Group.objects.get_or_create(name='Student')
    if created:
        print("✓ Created Student group")
    student_group.permissions.add(
        *item_perms.filter(codename__in=['add_item', 'view_item']),
        *transaction_perms.filter(codename__in=['add_transaction', 'view_transaction'])
    )
    
    # Create Teacher group
    teacher_group, created = Group.objects.get_or_create(name='Teacher')
    if created:
        print("✓ Created Teacher group")
    teacher_group.permissions.add(
        *item_perms.filter(codename__in=['add_item', 'view_item', 'change_item']),
        *transaction_perms.filter(codename__in=['add_transaction', 'view_transaction'])
    )
    
    # Create Admin group
    admin_group, created = Group.objects.get_or_create(name='Admin')
    if created:
        print("✓ Created Admin group")
    admin_group.permissions.add(*item_perms, *transaction_perms)
    
    print("✓ Groups and permissions set up successfully!")

def create_sample_data():
    """Create sample categories and tags."""
    print("\nCreating sample data...")
    
    # Categories
    categories = ['Textbook', 'Electronics', 'Clothing', 'Furniture', 'Sports Equipment', 'Instruments']
    for cat_name in categories:
        Category.objects.get_or_create(name=cat_name)
        print(f"✓ Created category: {cat_name}")
    
    # Sustainability Tags
    tags = ['Recycled', 'Organic', 'DigitalCopyAvailable', 'EcoFriendly', 'SecondHand']
    for tag_name in tags:
        SustainabilityTag.objects.get_or_create(name=tag_name)
        print(f"✓ Created tag: {tag_name}")
    
    print("✓ Sample data created!")

if __name__ == '__main__':
    setup_groups()
    create_sample_data()
    print("\n✓ Setup complete!")

