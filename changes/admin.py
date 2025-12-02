from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from .models import ChangeRequest, Approval, UserProfile

# Unregister the default User admin
admin.site.unregister(User)

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'email', 'first_name', 'last_name', 'get_role', 'is_staff', 'is_active', 'date_joined']
    list_filter = ['is_staff', 'is_superuser', 'is_active', 'date_joined']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    
    def get_role(self, obj):
        try:
            return obj.profile.get_role_display()
        except UserProfile.DoesNotExist:
            return 'No Profile'
    get_role.short_description = 'Role'

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'get_username', 'get_email', 'role', 'get_role_display']
    list_filter = ['role']
    search_fields = ['user__username', 'user__first_name', 'user__last_name', 'user__email']
    list_editable = ['role']
    
    def get_username(self, obj):
        return obj.user.username
    get_username.short_description = 'Username'
    get_username.admin_order_field = 'user__username'
    
    def get_email(self, obj):
        return obj.user.email
    get_email.short_description = 'Email'
    get_email.admin_order_field = 'user__email'
    
    def get_role_display(self, obj):
        return obj.get_role_display()
    get_role_display.short_description = 'Role Display'
    
    def changelist_view(self, request, extra_context=None):
        # Create profiles for users without profiles
        from django.contrib.auth.models import User
        users_without_profiles = User.objects.filter(profile__isnull=True)
        for user in users_without_profiles:
            UserProfile.objects.create(user=user, role='requester')
        return super().changelist_view(request, extra_context)

@admin.register(ChangeRequest)
class ChangeRequestAdmin(admin.ModelAdmin):
    list_display = ['reference_number', 'application_system', 'initiated_by', 'change_impact', 'status', 'created_at']
    list_filter = ['status', 'change_impact', 'change_type', 'risk_level', 'created_at']
    search_fields = ['reference_number', 'application_system', 'initiated_by__username']
    readonly_fields = ['reference_number', 'created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('reference_number', 'application_system', 'category', 'current_access_level', 'requested_access_level', 'site', 'requested_by')
        }),
        ('Request Details', {
            'fields': ('implement_by', 'initiated_by', 'change_type', 'status', 'expected_completion_date', 'document_attachment')
        }),
        ('Change Description', {
            'fields': ('reason_for_change', 'change_impact', 'change_impact_description', 'deployment_details', 'downtime_requirements')
        }),
        ('Risk Assessment', {
            'fields': ('risk_level', 'rollback_plan')
        }),
        ('Approvers', {
            'fields': ('customer_consent_approver', 'customer_business_head_approver', 'it_head_approver')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(Approval)
class ApprovalAdmin(admin.ModelAdmin):
    list_display = ['change_request', 'approver', 'level', 'status', 'approved_at']
    list_filter = ['status', 'level', 'approved_at', 'created_at']
    search_fields = ['change_request__reference_number', 'approver__username']
    readonly_fields = ['approval_token', 'created_at']

# Customize admin site
admin.site.site_header = "Change Management System"
admin.site.site_title = "Change Management"
admin.site.index_title = "Administration Panel"
