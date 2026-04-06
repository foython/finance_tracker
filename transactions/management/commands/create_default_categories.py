from django.core.management.base import BaseCommand
from transactions.models import Category

class Command(BaseCommand):
    help = 'Create default categories'

    def handle(self, *args, **options):
        defaults = [
            {'name': 'Salary', 'type': 'income'},
            {'name': 'Freelance', 'type': 'income'},
            {'name': 'Food', 'type': 'expense'},
            {'name': 'Transportation', 'type': 'expense'},
            {'name': 'Entertainment', 'type': 'expense'},
            {'name': 'Utilities', 'type': 'expense'},
            {'name': 'Rent', 'type': 'expense'},
        ]

        for cat_data in defaults:
            Category.objects.get_or_create(
                name=cat_data['name'],
                type=cat_data['type'],
                is_default=True,
                defaults={'user': None}
            )

        self.stdout.write(self.style.SUCCESS('Default categories created successfully'))