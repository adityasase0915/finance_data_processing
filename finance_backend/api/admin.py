from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import FinancialRecord


class FinancialRecordInline(admin.TabularInline):
    model = FinancialRecord
    extra = 1
    fields = ['amount', 'type', 'category', 'date', 'description']
    show_change_link = True


class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'get_role', 'is_active', 'is_staff']
    list_filter = ['is_active', 'is_staff', 'groups']
    search_fields = ['username', 'email']
    inlines = [FinancialRecordInline]

    def get_role(self, obj):
        if obj.is_staff:
            return 'Admin'
        elif obj.groups.filter(name='Analyst').exists():
            return 'Analyst'
        elif obj.groups.filter(name='Viewer').exists():
            return 'Viewer'
        return 'No Role'

    get_role.short_description = 'Role'


@admin.register(FinancialRecord)
class FinancialRecordAdmin(admin.ModelAdmin):
    list_display = ['id', 'amount', 'type', 'category', 'date', 'description', 'created_by', 'created_at']
    list_filter = ['type', 'category', 'date', 'created_by']
    search_fields = ['description', 'category', 'created_by__username']
    readonly_fields = ['created_at', 'updated_at']

    fieldsets = (
        ('Record Information', {
            'fields': ('amount', 'type', 'category', 'date', 'description')
        }),
        ('User Information', {
            'fields': ('created_by',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    list_per_page = 20
    date_hierarchy = 'date'

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(created_by=request.user)


admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

admin.site.site_header = 'Finance Management System'
admin.site.site_title = 'Finance Admin'
admin.site.index_title = 'Dashboard'