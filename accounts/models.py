from django.db import models
from django.contrib.auth.models import AbstractUser 
import random, string

# Create your models here.
class TimeStamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class CustomUser(AbstractUser, TimeStamped):     
    ROLE_CHOICES = (
        ('viewer', 'Viewer'),
        ('analyst', 'Analyst'),
        ('admin', 'Admin'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='viewer')
    

    def __str__(self):
        return f'{self.username} - {self.role}'