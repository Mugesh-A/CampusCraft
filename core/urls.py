from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home
    path('', views.home, name='home'),
    
    # Authentication
    path('signup/', views.signup, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('auth/firebase/', views.firebase_auth, name='firebase_auth'),
    
    # Items
    path('items/', views.ItemListView.as_view(), name='item_list'),
    path('items/ajax/', views.ItemAjaxDatatableView.as_view(), name='item_ajax_list'),
    path('items/<int:pk>/', views.ItemDetailView.as_view(), name='item_detail'),
    path('items/create/', views.ItemCreateView.as_view(), name='item_create'),
    path('items/<int:pk>/update/', views.ItemUpdateView.as_view(), name='item_update'),
    path('items/<int:pk>/delete/', views.ItemDeleteView.as_view(), name='item_delete'),
    
    # Transactions
    path('checkout/<int:item_id>/', views.checkout, name='checkout'),
    path('transactions/<int:pk>/', views.TransactionDetailView.as_view(), name='transaction_detail'),
    
    # User profiles
    path('dashboard/', views.dashboard, name='dashboard'),
    path('profile/<int:pk>/', views.profile_detail, name='profile_detail'),
    path('profile/update/', views.profile_update, name='profile_update'),
    
    # Categories
    path('categories/', views.CategoryListView.as_view(), name='category_list'),
    path('categories/create/', views.CategoryCreateView.as_view(), name='category_create'),
    path('categories/<int:pk>/update/', views.CategoryUpdateView.as_view(), name='category_update'),
    path('categories/<int:pk>/delete/', views.CategoryDeleteView.as_view(), name='category_delete'),
    
    # AJAX endpoints
    path('ajax/search/', views.ajax_search_items, name='ajax_search_items'),
    path('ajax/categories/', views.ajax_get_categories, name='ajax_get_categories'),
    path('ajax/categories/create/', views.ajax_create_category, name='ajax_create_category'),
]

