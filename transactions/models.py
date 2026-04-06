from django.db import models
from jsonschema import ValidationError
from accounts.models import CustomUser, TimeStamped

# Create your models here.

class Category(TimeStamped):
    name = models.CharField(max_length=50)
    user = models.ForeignKey(CustomUser, null=True, blank=True, on_delete=models.CASCADE)
    is_default = models.BooleanField(default=False)
    type = models.CharField(
        max_length=10,
        choices=[('income', 'Income'), ('expense', 'Expense')]
    )

    def clean(self):
        if self.user and Category.objects.filter(name=self.name, is_default=True).exists():
            raise ValidationError("Cannot create custom category with same name as default.")

    def __str__(self):
        return self.name

    class Meta:
        unique_together = ('name', 'user')
        

class Transaction(TimeStamped):
    
    TYPE_CHOICES = (
        ('income', 'Income'),
        ('expense', 'Expense'),
    )

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='transactions')
    date = models.DateField()
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.type.capitalize()} - {self.amount} ({self.category}) by {self.user.username}"

    class Meta:
        ordering = ['-date']
        indexes = [
        models.Index(fields=['user', 'type']),
        models.Index(fields=['date']),
    ]
