from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth.models import User, Group
from django.db.models import Sum, Q
from django.db.models.functions import TruncMonth
from datetime import datetime
from .models import FinancialRecord
from .serializers import (
    UserSerializer, UserCreateSerializer,
    FinancialRecordSerializer
)
from .permissions import *


@api_view(['POST'])
@permission_classes([AllowAny])
def register(request):
    serializer = UserCreateSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        viewer_group, _ = Group.objects.get_or_create(name='Viewer')
        user.groups.add(viewer_group)
        return Response({
            'user': UserSerializer(user).data,
            'message': 'User created successfully'
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@permission_classes([IsAuthenticated, IsAdmin])
def assign_role(request):
    user_id = request.data.get('user_id')
    role = request.data.get('role')

    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    if role not in ['Viewer', 'Analyst', 'Admin']:
        return Response({'error': 'Invalid role'}, status=status.HTTP_400_BAD_REQUEST)

    user.groups.clear()
    if role == 'Admin':
        user.is_staff = True
        user.save()
    else:
        user.is_staff = False
        user.save()
        group, _ = Group.objects.get_or_create(name=role)
        user.groups.add(group)

    return Response({'message': f'Role {role} assigned successfully'})


@api_view(['GET'])
@permission_classes([IsAuthenticated, IsAdmin])
def list_users(request):
    users = User.objects.all()
    serializer = UserSerializer(users, many=True)
    return Response(serializer.data)


@api_view(['PUT'])
@permission_classes([IsAuthenticated, IsAdmin])
def update_user_status(request, user_id):
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    is_active = request.data.get('is_active')
    if is_active is not None:
        user.is_active = is_active
        user.save()

    return Response(UserSerializer(user).data)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def financial_records(request):
    if request.method == 'GET':
        if request.user.is_staff:
            records = FinancialRecord.objects.all()
        elif request.user.groups.filter(name='Analyst').exists():
            records = FinancialRecord.objects.all()
        else:
            records = FinancialRecord.objects.filter(created_by=request.user)

        date_from = request.GET.get('date_from')
        date_to = request.GET.get('date_to')
        category = request.GET.get('category')
        record_type = request.GET.get('type')

        if date_from:
            records = records.filter(date__gte=date_from)
        if date_to:
            records = records.filter(date__lte=date_to)
        if category:
            records = records.filter(category=category)
        if record_type:
            records = records.filter(type=record_type)

        serializer = FinancialRecordSerializer(records, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        if not request.user.is_staff and not request.user.groups.filter(name='Analyst').exists():
            return Response({'error': 'Permission denied'},
                            status=status.HTTP_403_FORBIDDEN)

        serializer = FinancialRecordSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(created_by=request.user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def financial_record_detail(request, record_id):
    try:
        record = FinancialRecord.objects.get(id=record_id)
    except FinancialRecord.DoesNotExist:
        return Response({'error': 'Record not found'}, status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        if not request.user.is_staff and not request.user.groups.filter(
                name='Analyst').exists() and record.created_by != request.user:
            return Response({'error': 'Permission denied'},
                            status=status.HTTP_403_FORBIDDEN)

        serializer = FinancialRecordSerializer(record)
        return Response(serializer.data)

    elif request.method == 'PUT':
        if not request.user.is_staff and record.created_by != request.user:
            return Response({'error': 'Permission denied'},
                            status=status.HTTP_403_FORBIDDEN)

        serializer = FinancialRecordSerializer(record, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        if not request.user.is_staff and record.created_by != request.user:
            return Response({'error': 'Permission denied'},
                            status=status.HTTP_403_FORBIDDEN)

        record.delete()
        return Response({'message': 'Record deleted successfully'},
                        status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_summary(request):
    if request.user.is_staff:
        records = FinancialRecord.objects.all()
    elif request.user.groups.filter(name='Analyst').exists():
        records = FinancialRecord.objects.all()
    else:
        records = FinancialRecord.objects.filter(created_by=request.user)

    total_income = records.filter(type='income').aggregate(Sum('amount'))['amount__sum'] or 0
    total_expense = records.filter(type='expense').aggregate(Sum('amount'))['amount__sum'] or 0
    net_balance = total_income - total_expense

    category_totals = {}
    categories = records.values('category').distinct()
    for cat in categories:
        cat_income = records.filter(category=cat['category'], type='income').aggregate(Sum('amount'))[
                         'amount__sum'] or 0
        cat_expense = records.filter(category=cat['category'], type='expense').aggregate(Sum('amount'))[
                          'amount__sum'] or 0
        category_totals[cat['category']] = {'income': cat_income, 'expense': cat_expense,
                                            'net': cat_income - cat_expense}

    recent_activity = records.order_by('-date')[:10]
    recent_serializer = FinancialRecordSerializer(recent_activity, many=True)

    monthly_trends = records.annotate(month=TruncMonth('date')).values('month').annotate(
        total_income=Sum('amount', filter=Q(type='income')),
        total_expense=Sum('amount', filter=Q(type='expense'))
    ).order_by('month')

    return Response({
        'summary': {
            'total_income': total_income,
            'total_expense': total_expense,
            'net_balance': net_balance,
            'total_records': records.count(),
        },
        'category_totals': category_totals,
        'recent_activity': recent_serializer.data,
        'monthly_trends': list(monthly_trends)
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_categories(request):
    categories = FinancialRecord.objects.values_list('category', flat=True).distinct()
    return Response(list(categories))