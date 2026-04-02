from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

urlpatterns = [
    path('auth/register/', views.register, name='register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    path('users/', views.list_users, name='list_users'),
    path('users/assign-role/', views.assign_role, name='assign_role'),
    path('users/<int:user_id>/status/', views.update_user_status, name='update_user_status'),

    path('records/', views.financial_records, name='financial_records'),
    path('records/<int:record_id>/', views.financial_record_detail, name='financial_record_detail'),

    path('dashboard/', views.dashboard_summary, name='dashboard_summary'),
    path('categories/', views.get_categories, name='get_categories'),
]