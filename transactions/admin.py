from django.contrib import admin
from .models import Category, Transaction


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'is_default', 'created_at', 'updated_at')
    list_filter = ('is_default', 'user')
    search_fields = ('name', 'user__username')
    ordering = ('is_default', 'name')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('user', 'type', 'amount', 'category', 'date', 'created_at')
    list_filter = ('type', 'date', 'category', 'user')
    search_fields = ('category__name', 'user__username', 'notes')
    date_hierarchy = 'date'
    ordering = ('-date',)

