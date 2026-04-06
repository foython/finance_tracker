from django.db.models import Sum, Case, When, DecimalField, Value
from django.db.models.functions import TruncMonth
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status 

from transactions.models import Transaction
from accounts.models import CustomUser 
from .serializers import ( 
    AnalyticsFilterSerializer,
    AnalyticsSummarySerializer,
    CategoryBreakdownItemSerializer,
    MonthlyTotalItemSerializer,
    RecentTransactionSerializer,
    CategoryTotalSerializer,
)

analytics_filter_parameters = [
    OpenApiParameter(name='date_from', type=str, description='Filter transactions from this date (YYYY-MM-DD)'),
    OpenApiParameter(name='date_to', type=str, description='Filter transactions to this date (YYYY-MM-DD)'),
    OpenApiParameter(name='type', type=str, enum=['income', 'expense'], description='Filter by transaction type'),
]


def _get_transaction_queryset(request):
    # All users, including admins, see their own data by default
    return Transaction.objects.filter(user=request.user)

def _get_admin_transaction_queryset(request, user_id):
    # Only admins can use this, and it filters by a specific user_id
    if not request.user.role == 'admin':
        return Transaction.objects.none() # Non-admins get no data

    try:
        target_user = CustomUser.objects.get(pk=user_id)
    except CustomUser.DoesNotExist:
        return None # Indicate user not found

    return Transaction.objects.filter(user=target_user)


def _apply_filters(queryset, validated_data):
    if validated_data.get('date_from'):
        queryset = queryset.filter(date__gte=validated_data['date_from'])
    if validated_data.get('date_to'):
        queryset = queryset.filter(date__lte=validated_data['date_to'])
    if validated_data.get('type'):
        queryset = queryset.filter(type=validated_data['type'])
    return queryset


@extend_schema(
    tags=['Analytics'],
    methods=['GET'],
    parameters=analytics_filter_parameters,
    responses=AnalyticsSummarySerializer,
    description='Summary analytics for transactions with optional filters.'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_summary(request):
    serializer = AnalyticsFilterSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    filters = serializer.validated_data

    queryset = _apply_filters(_get_transaction_queryset(request), filters)

    total_income = queryset.filter(type='income').aggregate(total=Sum('amount'))['total'] or 0
    total_expense = queryset.filter(type='expense').aggregate(total=Sum('amount'))['total'] or 0
    balance = total_income - total_expense
    transaction_count = queryset.count()

    top_categories = (
        queryset
        .values('category__name', 'category__type')
        .annotate(amount=Sum('amount'))
        .order_by('-amount')[:5]
    )
    top_categories_data = [
        {
            'category': row['category__name'],
            'type': row['category__type'],
            'amount': row['amount'] or 0,
        }
        for row in top_categories
    ]

    response = {
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'transaction_count': transaction_count,
        'top_categories': top_categories_data,
    }
    return Response(AnalyticsSummarySerializer(response).data)


@extend_schema(
    tags=['Analytics'],
    methods=['GET'],
    parameters=analytics_filter_parameters,
    responses=CategoryBreakdownItemSerializer(many=True),
    description='Category-based breakdown of transactions with optional filters.'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_category_breakdown(request):
    serializer = AnalyticsFilterSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    filters = serializer.validated_data

    queryset = _apply_filters(_get_transaction_queryset(request), filters)
    breakdown = (
        queryset
        .values('category__name', 'category__type')
        .annotate(amount=Sum('amount'))
        .order_by('-amount')
    )

    data = [
        {
            'category': row['category__name'],
            'type': row['category__type'],
            'amount': row['amount'] or 0,
        }
        for row in breakdown
    ]
    return Response(CategoryBreakdownItemSerializer(data, many=True).data)


@extend_schema(
    tags=['Analytics'],
    methods=['GET'],
    parameters=[
        OpenApiParameter(name='category_id', type=int, required=True, description='Category ID to get total for'),
    ] + analytics_filter_parameters,
    responses=CategoryTotalSerializer,
    description='Total amount for a specific category with optional filters.'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_category_total(request):
    category_id = request.query_params.get('category_id')
    if not category_id:
        return Response({'error': 'category_id is required'}, status=400)

    try:
        category_id = int(category_id)
    except ValueError:
        return Response({'error': 'Invalid category_id'}, status=400)

    serializer = AnalyticsFilterSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    filters = serializer.validated_data

    queryset = _apply_filters(_get_transaction_queryset(request), filters)
    queryset = queryset.filter(category_id=category_id)
    total = queryset.aggregate(total=Sum('amount'))['total'] or 0

    return Response(CategoryTotalSerializer({'category_id': category_id, 'total_amount': total}).data)


@extend_schema(
    tags=['Analytics'],
    methods=['GET'],
    parameters=analytics_filter_parameters,
    responses=MonthlyTotalItemSerializer(many=True),
    description='Monthly totals for income and expenses with optional filters.'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_monthly_totals(request):
    serializer = AnalyticsFilterSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    filters = serializer.validated_data

    queryset = _apply_filters(_get_transaction_queryset(request), filters)
    monthly = (
        queryset
        .annotate(month=TruncMonth('date'))
        .values('month')
        .annotate(
            income=Sum(
                Case(
                    When(type='income', then='amount'),
                    default=Value(0),
                    output_field=DecimalField(),
                )
            ),
            expense=Sum(
                Case(
                    When(type='expense', then='amount'),
                    default=Value(0),
                    output_field=DecimalField(),
                )
            ),
        )
        .order_by('month')
    )

    data = [
        {
            'month': row['month'].strftime('%Y-%m') if row['month'] else '',
            'income': row['income'] or 0,
            'expense': row['expense'] or 0,
            'balance': (row['income'] or 0) - (row['expense'] or 0),
        }
        for row in monthly
    ]
    return Response(MonthlyTotalItemSerializer(data, many=True).data)


@extend_schema(
    tags=['Analytics'],
    methods=['GET'],
    responses=RecentTransactionSerializer(many=True),
    description='Recent activity for the logged-in user.'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def analytics_recent_activity(request):
    queryset = _get_transaction_queryset(request).order_by('-date', '-created_at')[:5]
    serializer = RecentTransactionSerializer(queryset, many=True)
    return Response({'recent_transactions': serializer.data})


@extend_schema(
    tags=['Analytics (Admin)'],
    methods=['GET'],
    parameters=[
        OpenApiParameter(name='user_id', type=int, required=True, description='ID of the user to get analytics for.'),
    ] + analytics_filter_parameters,
    responses=AnalyticsSummarySerializer,
    description='Admin-only: Summary analytics for a specific user with optional filters.'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated]) 
def admin_analytics_summary_for_user(request):
    if not request.user.role == 'admin':
        return Response(
            {'detail': 'Only admin users can access this endpoint.'},
            status=status.HTTP_403_FORBIDDEN
        )

    user_id = request.query_params.get('user_id')
    if not user_id:
        return Response({'error': 'user_id is required'}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user_id = int(user_id)
    except ValueError:
        return Response({'error': 'Invalid user_id'}, status=status.HTTP_400_BAD_REQUEST)

    queryset = _get_admin_transaction_queryset(request, user_id)
    if queryset is None: 
        return Response({'detail': 'User not found.'}, status=status.HTTP_404_NOT_FOUND)
    if not queryset: 
        pass

    serializer = AnalyticsFilterSerializer(data=request.query_params)
    serializer.is_valid(raise_exception=True)
    filters = serializer.validated_data

    queryset = _apply_filters(queryset, filters)

    total_income = queryset.filter(type='income').aggregate(total=Sum('amount'))['total'] or 0
    total_expense = queryset.filter(type='expense').aggregate(total=Sum('amount'))['total'] or 0
    balance = total_income - total_expense
    transaction_count = queryset.count()

    top_categories = (
        queryset
        .values('category__name', 'category__type')
        .annotate(amount=Sum('amount'))
        .order_by('-amount')[:5]
    )
    top_categories_data = [
        {
            'category': row['category__name'],
            'type': row['category__type'],
            'amount': row['amount'] or 0,
        }
        for row in top_categories
    ]

    response = {
        'total_income': total_income,
        'total_expense': total_expense,
        'balance': balance,
        'transaction_count': transaction_count,
        'top_categories': top_categories_data,
    }
    return Response(AnalyticsSummarySerializer(response).data)

