"""
Management command to set up user groups and permissions.
Run: python manage.py setup_groups
"""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from core.models import Item, Transaction


class Command(BaseCommand):
    help = 'Creates Student, Teacher, and Admin groups with appropriate permissions'

    def handle(self, *args, **options):
        # Get content types
        item_ct = ContentType.objects.get_for_model(Item)
        transaction_ct = ContentType.objects.get_for_model(Transaction)

        # Get permissions
        item_perms = Permission.objects.filter(content_type=item_ct)
        transaction_perms = Permission.objects.filter(content_type=transaction_ct)

        # Create Student group
        student_group, created = Group.objects.get_or_create(name='Student')
        if created:
            self.stdout.write(self.style.SUCCESS('Created Student group'))
        else:
            self.stdout.write('Student group already exists')

        # Student permissions: add, view items
        student_group.permissions.add(
            *item_perms.filter(codename__in=['add_item', 'view_item']),
            *transaction_perms.filter(codename__in=['add_transaction', 'view_transaction'])
        )

        # Create Teacher group
        teacher_group, created = Group.objects.get_or_create(name='Teacher')
        if created:
            self.stdout.write(self.style.SUCCESS('Created Teacher group'))
        else:
            self.stdout.write('Teacher group already exists')

        # Teacher permissions: same as Student, plus change items (for featured items)
        teacher_group.permissions.add(
            *item_perms.filter(codename__in=['add_item', 'view_item', 'change_item']),
            *transaction_perms.filter(codename__in=['add_transaction', 'view_transaction'])
        )

        # Create Admin group
        admin_group, created = Group.objects.get_or_create(name='Admin')
        if created:
            self.stdout.write(self.style.SUCCESS('Created Admin group'))
        else:
            self.stdout.write('Admin group already exists')

        # Admin gets all permissions
        admin_group.permissions.add(*item_perms, *transaction_perms)

        self.stdout.write(self.style.SUCCESS('Successfully set up all groups and permissions!'))

