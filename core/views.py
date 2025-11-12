from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.http import JsonResponse, HttpResponse
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .utils import generate_upi_qr_code
import base64
import json
try:
    from ajax_datatable.views import AjaxDatatableView
except ImportError:
    # Fallback if package not installed
    AjaxDatatableView = None
from .models import Item, Transaction, Profile, Category
from .forms import SignUpForm, ItemForm, ProfileUpdateForm, CategoryForm


def home(request):
    """Home page showing featured items."""
    featured_items = Item.objects.filter(is_available=True).order_by('-created_at')[:6]
    return render(request, 'core/home.html', {'featured_items': featured_items})


def logout_view(request):
    """Custom logout view that always redirects to login page."""
    logout(request)
    return redirect('login')


class ItemListView(ListView):
    """Display all available items."""
    model = Item
    template_name = 'core/item_list.html'
    context_object_name = 'items'
    paginate_by = 12

    def get_queryset(self):
        queryset = Item.objects.filter(is_available=True).select_related('owner', 'category')
        
        # Search
        search_query = self.request.GET.get('q')
        if search_query:
            queryset = queryset.filter(
                Q(title__icontains=search_query) | Q(description__icontains=search_query)
            )
        
        # Filter by category
        category = self.request.GET.get('category')
        if category:
            queryset = queryset.filter(category_id=category)
        
        # Filter by listing type
        listing_type = self.request.GET.get('listing_type')
        if listing_type:
            queryset = queryset.filter(listing_type=listing_type)
        
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context


class ItemDetailView(DetailView):
    """Display item details."""
    model = Item
    template_name = 'core/item_detail.html'
    context_object_name = 'item'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['related_items'] = Item.objects.filter(
            category=self.object.category,
            is_available=True
        ).exclude(pk=self.object.pk)[:4]
        return context


class ItemCreateView(LoginRequiredMixin, CreateView):
    """Create a new item listing."""
    model = Item
    form_class = ItemForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('item_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class ItemUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    """Update an existing item."""
    model = Item
    form_class = ItemForm
    template_name = 'core/item_form.html'
    success_url = reverse_lazy('item_list')

    def test_func(self):
        item = self.get_object()
        return item.can_edit(self.request.user)


class ItemDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    """Delete an item."""
    model = Item
    template_name = 'core/item_confirm_delete.html'
    success_url = reverse_lazy('item_list')

    def test_func(self):
        item = self.get_object()
        return item.can_delete(self.request.user)


if AjaxDatatableView:
    class ItemAjaxDatatableView(AjaxDatatableView):
        """AJAX DataTable view for real-time inventory."""
        model = Item
        title = 'Item Inventory'
        initial_order = [["created_at", "desc"]]
        length_menu = [[10, 20, 50, 100], [10, 20, 50, 100]]
        search_values_separator = " "

        column_defs = [
            {'name': 'id', 'visible': False},
            {'name': 'title', 'visible': True},
            {'name': 'owner', 'foreign_field': 'owner__username', 'visible': True},
            {'name': 'category', 'foreign_field': 'category__name', 'visible': True},
            {'name': 'listing_type', 'visible': True},
            {'name': 'price', 'visible': True},
            {'name': 'is_available', 'visible': True},
            {'name': 'created_at', 'visible': True},
        ]

        def get_queryset(self, qs):
            # Only show available items to non-staff users
            if not self.request.user.is_staff:
                qs = qs.filter(is_available=True)
            return qs.select_related('owner', 'category')
else:
    # Fallback to regular ListView if ajax_datatable not available
    class ItemAjaxDatatableView(LoginRequiredMixin, ListView):
        """Fallback view for inventory (requires ajax_datatable package for full functionality)."""
        model = Item
        template_name = 'core/item_ajax_list.html'
        context_object_name = 'items'
        
        def get_queryset(self):
            qs = Item.objects.all().select_related('owner', 'category')
            if not self.request.user.is_staff:
                qs = qs.filter(is_available=True)
            return qs


@csrf_exempt
@require_http_methods(["POST"])
def firebase_auth(request):
    """Handle Firebase authentication callback."""
    try:
        data = json.loads(request.body)
        email = data.get('email')
        display_name = data.get('displayName', '')
        uid = data.get('uid')
        
        # Only allow @karpagamtech.ac.in emails
        if not email or not email.endswith('@karpagamtech.ac.in'):
            return JsonResponse({
                'success': False,
                'error': 'Only @karpagamtech.ac.in emails are allowed for Google authentication'
            }, status=400)
        
        # Check if user exists
        try:
            user = User.objects.get(email=email)
            # User exists, log them in
            login(request, user)
            
            # Check if profile needs to be updated (has default values)
            profile = user.profile
            if (profile.year_joined == 2024 and profile.dept == 'cs' and 
                profile.section == 'a' and profile.roll == '000'):
                # Profile has default values, redirect to update
                return JsonResponse({
                    'success': True, 
                    'redirect': '/profile/update/',
                    'message': 'Please complete your profile details.'
                })
            
            return JsonResponse({'success': True, 'redirect': '/dashboard/'})
        except User.DoesNotExist:
            # User doesn't exist, create account
            # Extract username from email (before @)
            username = email.split('@')[0]
            # Make username unique if needed
            base_username = username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
            
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=display_name.split()[0] if display_name else '',
                last_name=' '.join(display_name.split()[1:]) if len(display_name.split()) > 1 else ''
            )
            
            # Create profile (will need to be updated with college details)
            from .models import Profile
            Profile.objects.create(
                user=user,
                year_joined=2024,  # Default, user should update
                dept='cs',  # Default, user should update
                section='a',  # Default, user should update
                roll='000'  # Default, user should update
            )
            
            # Assign to Student group
            from django.contrib.auth.models import Group
            try:
                student_group = Group.objects.get(name='Student')
                user.groups.add(student_group)
            except Group.DoesNotExist:
                pass
            
            login(request, user)
            return JsonResponse({
                'success': True,
                'redirect': '/profile/update/',
                'message': 'Account created! Please update your profile details.'
            })
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'error': 'Invalid JSON data'}, status=400)
    except Exception as e:
        import traceback
        print(f"Firebase auth error: {str(e)}")
        print(traceback.format_exc())
        return JsonResponse({'success': False, 'error': f'Server error: {str(e)}'}, status=500)


def signup(request):
    """User registration with college email validation."""
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Assign to Student group by default
            from django.contrib.auth.models import Group
            try:
                student_group = Group.objects.get(name='Student')
                user.groups.add(student_group)
            except Group.DoesNotExist:
                # If Student group doesn't exist, skip (admin can assign later)
                pass
            login(request, user)
            return redirect('dashboard')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def dashboard(request):
    """User dashboard based on role."""
    user = request.user
    context = {
        'user': user,
    }

    if user.is_staff:
        # Admin dashboard
        context.update({
            'total_items': Item.objects.count(),
            'total_users': user.__class__.objects.count(),
            'pending_transactions': Transaction.objects.filter(status='pending').count(),
            'recent_items': Item.objects.order_by('-created_at')[:10],
        })
        template = 'core/admin_dashboard.html'
    elif user.groups.filter(name='Teacher').exists():
        # Teacher dashboard
        context.update({
            'my_items': Item.objects.filter(owner=user),
            'my_transactions': Transaction.objects.filter(
                Q(buyer=user) | Q(seller=user)
            ).order_by('-date')[:10],
        })
        template = 'core/teacher_dashboard.html'
    else:
        # Student dashboard
        context.update({
            'my_items': Item.objects.filter(owner=user),
            'my_transactions': Transaction.objects.filter(
                Q(buyer=user) | Q(seller=user)
            ).order_by('-date')[:10],
        })
        template = 'core/student_dashboard.html'

    return render(request, template, context)


@login_required
def profile_detail(request, pk):
    """View user profile."""
    profile_user = get_object_or_404(request.user.__class__, pk=pk)
    profile = get_object_or_404(Profile, user=profile_user)
    items = Item.objects.filter(owner=profile_user, is_available=True)
    return render(request, 'core/profile_detail.html', {
        'profile_user': profile_user,
        'profile': profile,
        'items': items
    })


@login_required
def profile_update(request):
    """Update user profile."""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, instance=request.user.profile)
        if form.is_valid():
            form.save()
            from django.contrib import messages
            messages.success(request, 'Profile updated successfully!')
            return redirect('dashboard')
    else:
        form = ProfileUpdateForm(instance=request.user.profile)
    return render(request, 'core/profile_update.html', {'form': form})


@login_required
def checkout(request, item_id):
    """Checkout process with UPI QR code generation."""
    item = get_object_or_404(Item, pk=item_id, is_available=True)
    
    if request.method == 'POST':
        if item.owner == request.user:
            return JsonResponse({'error': 'Cannot purchase your own item'}, status=400)
        
        # Check if seller has UPI ID
        seller_profile = item.owner.profile
        if not seller_profile.upi_id:
            return render(request, 'core/checkout.html', {
                'item': item,
                'error': 'Seller has not set up UPI ID. Please contact the seller.'
            })
        
        # Create transaction
        transaction = Transaction.objects.create(
            item=item,
            buyer=request.user,
            seller=item.owner,
            amount=item.price,
            type='purchase' if item.listing_type == 'sale' else item.listing_type,
            status='pending'
        )
        
        # Generate QR code
        qr_buffer = generate_upi_qr_code(
            upi_id=seller_profile.upi_id,
            amount=float(item.price),
            transaction_id=str(transaction.pk)
        )
        
        # Convert QR code to base64 for display
        qr_base64 = base64.b64encode(qr_buffer.getvalue()).decode('utf-8')
        
        # Mark item as unavailable
        item.is_available = False
        item.save()
        
        return render(request, 'core/checkout.html', {
            'item': item,
            'transaction': transaction,
            'qr_code': qr_base64,
            'seller_upi': seller_profile.upi_id,
            'amount': item.price
        })
    
    return render(request, 'core/checkout.html', {'item': item})


class TransactionDetailView(LoginRequiredMixin, DetailView):
    """View transaction details."""
    model = Transaction
    template_name = 'core/transaction_detail.html'
    context_object_name = 'transaction'

    def get_queryset(self):
        # Users can only see their own transactions or be staff
        if self.request.user.is_staff:
            return Transaction.objects.all()
        return Transaction.objects.filter(
            Q(buyer=self.request.user) | Q(seller=self.request.user)
        )


# AJAX views for search and filtering
def ajax_search_items(request):
    """AJAX endpoint for searching items."""
    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    listing_type = request.GET.get('listing_type', '')
    items = Item.objects.filter(is_available=True)

    if query:
        items = items.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )
    if category_id:
        items = items.filter(category_id=category_id)
    if listing_type:
        items = items.filter(listing_type=listing_type)

    items = items[:20]  # Limit results

    data = [{
        'id': item.id,
        'title': item.title,
        'price': str(item.price),
        'listing_type': item.get_listing_type_display(),
        'category': item.category.name if item.category else '',
        'url': item.get_absolute_url(),
    } for item in items]

    return JsonResponse({'items': data})


def ajax_get_categories(request):
    """AJAX endpoint to get all categories."""
    categories = Category.objects.all().values('id', 'name')
    return JsonResponse({'categories': list(categories)})


# Category Management Views
class CategoryListView(ListView):
    """List all categories."""
    model = Category
    template_name = 'core/category_list.html'
    context_object_name = 'categories'
    
    def get_queryset(self):
        """Annotate categories with count of available items."""
        return Category.objects.annotate(
            available_items_count=Count('items', filter=Q(items__is_available=True))
        )


class CategoryCreateView(LoginRequiredMixin, CreateView):
    """Create a new category (all logged-in users can create)."""
    model = Category
    form_class = CategoryForm
    template_name = 'core/category_form.html'
    success_url = reverse_lazy('category_list')
    
    def get_success_url(self):
        # If opened from item form, redirect back with parameter
        referer = self.request.META.get('HTTP_REFERER', '')
        if 'item' in referer and 'create' in referer:
            return reverse_lazy('item_create') + '?category_created=1'
        elif 'item' in referer and 'update' in referer:
            # Extract item ID from referer if possible
            return self.request.META.get('HTTP_REFERER', reverse_lazy('category_list'))
        return super().get_success_url()


class CategoryUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Update a category (staff only)."""
    model = Category
    form_class = CategoryForm
    template_name = 'core/category_form.html'
    success_url = reverse_lazy('category_list')
    permission_required = 'core.change_category'


class CategoryDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Delete a category (staff only)."""
    model = Category
    template_name = 'core/category_confirm_delete.html'
    success_url = reverse_lazy('category_list')
    permission_required = 'core.delete_category'


# AJAX endpoint to create category quickly
@login_required
def ajax_create_category(request):
    """Quick create category via AJAX (for staff/teachers)."""
    if not (request.user.is_staff or request.user.groups.filter(name__in=['Teacher', 'Admin']).exists()):
        return JsonResponse({'error': 'Permission denied'}, status=403)
    
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            try:
                category = Category.objects.create(name=name)
                return JsonResponse({'success': True, 'id': category.id, 'name': category.name})
            except Exception as e:
                return JsonResponse({'error': str(e)}, status=400)
    return JsonResponse({'error': 'Invalid request'}, status=400)

