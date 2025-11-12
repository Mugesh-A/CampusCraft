from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Profile, Category, SustainabilityTag, Item, Transaction


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'year_joined', 'dept', 'section', 'roll', 'upi_id']
    list_filter = ['dept', 'section', 'year_joined']
    search_fields = ['user__username', 'user__email', 'roll', 'upi_id']
    raw_id_fields = ['user']


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name', 'description']


@admin.register(SustainabilityTag)
class SustainabilityTagAdmin(admin.ModelAdmin):
    list_display = ['name', 'description']
    search_fields = ['name']


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ['title', 'owner', 'category', 'listing_type', 'price', 'is_available', 'created_at']
    list_filter = ['listing_type', 'category', 'is_available', 'condition', 'created_at']
    search_fields = ['title', 'description', 'owner__username']
    raw_id_fields = ['owner', 'category']
    filter_horizontal = ['tags']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['item', 'buyer', 'seller', 'amount', 'type', 'status', 'date']
    list_filter = ['type', 'status', 'date']
    search_fields = ['item__title', 'buyer__username', 'seller__username']
    raw_id_fields = ['item', 'buyer', 'seller']
    readonly_fields = ['date']

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        # Non-superuser admins see only their own transactions
        return qs.filter(buyer=request.user) | qs.filter(seller=request.user)


# Extend User admin to show profile inline
class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'


class UserAdmin(BaseUserAdmin):
    inlines = [ProfileInline]


# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)

