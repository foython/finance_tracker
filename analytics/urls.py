from django.urls import path
from . import views

urlpatterns = [
    path('summary/', views.analytics_summary, name='analytics-summary'),
    path('category-breakdown/', views.analytics_category_breakdown, name='analytics-category-breakdown'),
    path('category-total/', views.analytics_category_total, name='analytics-category-total'),
    path('monthly-totals/', views.analytics_monthly_totals, name='analytics-monthly-totals'),
    path('recent-activity/', views.analytics_recent_activity, name='analytics-recent-activity'),
    path('admin/summary-for-user/', views.admin_analytics_summary_for_user, name='admin-analytics-summary-for-user'),
]
