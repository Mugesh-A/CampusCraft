from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
from django.core.validators import RegexValidator
from django.conf import settings

# Try to import encryption, fallback to regular field if not available
try:
    from django_cryptography.fields import encrypt
    ENCRYPTION_AVAILABLE = True
except ImportError:
    # Fallback: use regular TextField (encryption can be added later)
    ENCRYPTION_AVAILABLE = False
    def encrypt(field):
        return field


class Profile(models.Model):
    """Extended user profile with college-specific information."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    year_joined = models.IntegerField(help_text="Year of joining (e.g., 2022)")
    dept = models.CharField(max_length=10, choices=[
        ('ec', 'Electronics & Communication'),
        ('ee', 'Electrical Engineering'),
        ('cs', 'Computer Science'),
        ('me', 'Mechanical Engineering'),
    ])
    section = models.CharField(max_length=1, choices=[('a', 'A'), ('b', 'B')])
    roll = models.CharField(max_length=10, help_text="Roll number")
    upi_id = models.CharField(max_length=100, blank=True, null=True, help_text="UPI ID for receiving payments (e.g., username@paytm)")

    def __str__(self):
        return f"{self.user.username} - {self.dept.upper()} {self.section.upper()}"

    def get_absolute_url(self):
        return reverse('profile_detail', kwargs={'pk': self.user.pk})


class Category(models.Model):
    """Item categories (e.g., Textbook, Instrument, Clothing)."""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Categories"
        ordering = ['name']

    def __str__(self):
        return self.name


class SustainabilityTag(models.Model):
    """Eco-friendly tags for items."""
    name = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Item(models.Model):
    """Represents a posted item for sale, rent, or exchange."""
    LISTING_TYPE_CHOICES = [
        ('sale', 'For Sale'),
        ('rent', 'For Rent'),
        ('exchange', 'For Exchange'),
    ]

    CONDITION_CHOICES = [
        ('new', 'New'),
        ('like_new', 'Like New'),
        ('good', 'Good'),
        ('fair', 'Fair'),
        ('poor', 'Poor'),
    ]

    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='items')
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    listing_type = models.CharField(max_length=10, choices=LISTING_TYPE_CHOICES)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='items')
    condition = models.CharField(max_length=10, choices=CONDITION_CHOICES, default='good')
    tags = models.ManyToManyField(SustainabilityTag, blank=True, related_name='items')
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    image = models.ImageField(upload_to='item_images/', blank=True, null=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.get_listing_type_display()}"

    def get_absolute_url(self):
        return reverse('item_detail', kwargs={'pk': self.pk})

    def can_edit(self, user):
        """Check if user can edit this item."""
        return user == self.owner or user.is_staff

    def can_delete(self, user):
        """Check if user can delete this item."""
        return user == self.owner or user.is_staff


class Transaction(models.Model):
    """Records a purchase or rental transaction."""
    TRANSACTION_TYPE_CHOICES = [
        ('purchase', 'Purchase'),
        ('rental', 'Rental'),
        ('exchange', 'Exchange'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    item = models.ForeignKey(Item, on_delete=models.CASCADE, related_name='transactions')
    buyer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='purchases')
    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sales')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    type = models.CharField(max_length=10, choices=TRANSACTION_TYPE_CHOICES)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    date = models.DateTimeField(auto_now_add=True)
    # Encrypted fields for sensitive payment details
    # Note: In production, use proper encryption library compatible with Django 5.2+
    payment_details = models.TextField(blank=True, null=True, help_text="Payment details (should be encrypted in production)")
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"{self.buyer.username} -> {self.seller.username}: {self.item.title}"

    def get_absolute_url(self):
        return reverse('transaction_detail', kwargs={'pk': self.pk})

