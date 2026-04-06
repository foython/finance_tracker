from django.urls import path
from . import views

urlpatterns = [
    path('categories/', views.category_list_create, name='category-list-create'),
    path('categories/<int:pk>/', views.category_detail, name='category-detail'),
    path('transactions/', views.transaction_list_create, name='transaction-list-create'),
    path('transactions/<int:pk>/', views.transaction_detail, name='transaction-detail'),
]
