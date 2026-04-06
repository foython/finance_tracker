from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns = [    
    
    path('normal_register/', views.normal_register, name='register'),    
    path('login/', views.normal_login, name='login'),
    path('token/refresh/', views.token_refresh, name='token_refresh'),
   
]
