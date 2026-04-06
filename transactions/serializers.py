from rest_framework import serializers
from .models import Category, Transaction


class CategoryFilterSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=['income', 'expense'], required=False)


class CategorySerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = Category
        fields = ('id', 'name', 'type', 'is_default', 'user', 'created_at', 'updated_at')

    def validate_name(self, value):
        name = value.strip()
        user = self.context['request'].user
        existing = Category.objects.filter(name__iexact=name, user=user)
        if self.instance is not None:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise serializers.ValidationError('You already have a category with this name.')
        return name


class TransactionFilterSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=['income', 'expense'], required=False)
    category_id = serializers.IntegerField(required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)


class TransactionSerializer(serializers.ModelSerializer):
    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())
    category_name = serializers.CharField(source='category.name', read_only=True)
    created_at = serializers.DateTimeField(read_only=True)
    updated_at = serializers.DateTimeField(read_only=True)

    class Meta:
        model = Transaction
        fields = (
            'id',
            'user',
            'amount',
            'type',
            'category',
            'category_name',
            'date',
            'notes',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('user', 'category_name', 'created_at', 'updated_at')

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError('Amount must be greater than zero.')
        return value
