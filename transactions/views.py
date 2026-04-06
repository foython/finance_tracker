from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework import status

from .models import Category, Transaction
from .serializers import CategorySerializer, TransactionSerializer, TransactionFilterSerializer, CategoryFilterSerializer


def _is_admin_or_analyst(user):
    return getattr(user, 'role', None) in ('analyst', 'admin')


def _is_owner_or_admin(user, obj):
    return obj.user == user or getattr(user, 'role', None) == 'admin'


def _can_edit_transactions(user, obj=None):
    if getattr(user, 'role', None) == 'admin':
        return True
    if getattr(user, 'role', None) == 'analyst':
        return obj is None or obj.user == user
    return False


@extend_schema(
    tags=['Transactions'],
    methods=['GET'],
    parameters=[CategoryFilterSerializer],
    responses=CategorySerializer(many=True),
    description='List default and user categories, optionally filtered by type (?type=income or ?type=expense).'
)
@extend_schema(
    tags=['Transactions'],
    methods=['POST'],
    request=CategorySerializer,
    responses=CategorySerializer,
    description='Create a new category (analyst/admin only).'
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def category_list_create(request):
    if request.method == 'GET':
        filter_serializer = CategoryFilterSerializer(data=request.query_params)
        filter_serializer.is_valid(raise_exception=True)
        filters = filter_serializer.validated_data

        categories = Category.objects.filter(Q(is_default=True) | Q(user=request.user))
        if filters.get('type'):
            categories = categories.filter(type=filters['type'])
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data)

    if not _is_admin_or_analyst(request.user):
        return Response(
            {'detail': 'Only analyst or admin users can create categories.'},
            status=status.HTTP_403_FORBIDDEN
        )

    serializer = CategorySerializer(data=request.data, context={'request': request})
    serializer.is_valid(raise_exception=True)
    is_default = request.data.get('is_default', False)
    if not getattr(request.user, 'role', None) == 'admin':
        is_default = False  
    serializer.save(user=request.user, is_default=is_default)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@extend_schema(
    tags=['Transactions'],
    request=CategorySerializer,
    responses=CategorySerializer,
    description='Retrieve, update, or delete a category. Default categories cannot be modified by analysts.'
)
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def category_detail(request, pk):
    category = get_object_or_404(Category, pk=pk)

    if request.method == 'GET':
        serializer = CategorySerializer(category)
        return Response(serializer.data)

    if not _is_admin_or_analyst(request.user):
        return Response(
            {'detail': 'Only analyst or admin users can modify categories.'},
            status=status.HTTP_403_FORBIDDEN
        )

    if category.user is None and request.user.role != 'admin':
        return Response(
            {'detail': 'Default categories may only be modified by an admin.'},
            status=status.HTTP_403_FORBIDDEN
        )

    if request.method in ('PUT', 'PATCH'):
        data = request.data.copy()
        if 'is_default' in data and data['is_default'] and request.user.role != 'admin':
            return Response(
                {'detail': 'Only admins can set categories as default.'},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer = CategorySerializer(category, data=data, partial=(request.method == 'PATCH'), context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    category.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(
    tags=['Transactions'],
    methods=['GET'],
    parameters=[TransactionFilterSerializer],
    responses=TransactionSerializer(many=True),
    description='List transactions with optional filters (?type=income/expense, ?category_id=ID, ?date_from=YYYY-MM-DD, ?date_to=YYYY-MM-DD).'
)
@extend_schema(
    tags=['Transactions'],
    methods=['POST'],
    request=TransactionSerializer,
    responses=TransactionSerializer,
    description='Create a new transaction for the logged-in user.'
)
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def transaction_list_create(request):    
    if request.method == 'POST':
        if not _is_admin_or_analyst(request.user):
            return Response(
                {'detail': 'Only analyst or admin users can create transactions.'},
                status=status.HTTP_403_FORBIDDEN
            )
        serializer = TransactionSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    
    user_role = getattr(request.user, 'role', None)
    if user_role == 'admin':
        queryset = Transaction.objects.all()
    else:
        queryset = Transaction.objects.filter(user=request.user)

    filter_serializer = TransactionFilterSerializer(data=request.query_params)
    filter_serializer.is_valid(raise_exception=True)
    filters = filter_serializer.validated_data

    queryset = queryset.filter(**{k: v for k, v in filters.items() if v is not None})

    paginator = PageNumberPagination()
    page = paginator.paginate_queryset(queryset, request)
    if page is not None:
        serializer = TransactionSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    serializer = TransactionSerializer(queryset, many=True)
    return Response(serializer.data)


@extend_schema(
    tags=['Transactions'],
    request=TransactionSerializer,
    responses=TransactionSerializer,
    description='Retrieve, update, or delete a single transaction if the user owns it or is admin.'
)
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def transaction_detail(request, pk):
    transaction = get_object_or_404(Transaction, pk=pk)

    if request.method == 'GET':
        serializer = TransactionSerializer(transaction)
        return Response(serializer.data)

    if not _can_edit_transactions(request.user, transaction):
        return Response(
            {'detail': 'Only analyst or admin users can modify transactions.'},
            status=status.HTTP_403_FORBIDDEN
        )

    if request.method in ('PUT', 'PATCH'):
        serializer = TransactionSerializer(transaction, data=request.data, partial=(request.method == 'PATCH'), context={'request': request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    if request.method == 'DELETE':
        transaction.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

