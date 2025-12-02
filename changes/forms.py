from django import forms
from django.contrib.auth.models import User
from .models import ChangeRequest, Approval, UserProfile

class ChangeRequestForm(forms.ModelForm):
    class Meta:
        model = ChangeRequest
        fields = [
            'application_system', 'category', 'current_access_level', 'requested_access_level', 'site',
            'expected_completion_date', 'document_attachment', 'requested_by',
            'implement_by', 'raised_date', 'change_type', 'downtime_requirements', 'deployment_details',
            'reason_for_change', 'change_impact', 'change_impact_description', 
            'risk_level', 'rollback_plan', 'customer_consent_approver', 'it_head_approver'
        ]
        widgets = {
            'application_system': forms.Select(attrs={'class': 'form-select', 'id': 'id_application_system'}),
            'category': forms.Select(attrs={'class': 'form-select', 'id': 'id_category'}),
            'current_access_level': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Current access level'}),
            'requested_access_level': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Requested access level'}),
            'site': forms.Select(attrs={'class': 'form-select'}),
            'expected_completion_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'document_attachment': forms.FileInput(attrs={'class': 'form-control'}),
            'requested_by': forms.Select(attrs={'class': 'form-select'}),
            'implement_by': forms.Select(attrs={'class': 'form-select'}),
            'raised_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'change_type': forms.Select(attrs={'class': 'form-select'}),
            'downtime_requirements': forms.Select(attrs={'class': 'form-select'}),
            'deployment_details': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Detailed deployment steps and procedures'}),
            'reason_for_change': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe the reason for this change'}),
            'change_impact': forms.Select(attrs={'class': 'form-select'}),
            'change_impact_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe the impact of this change'}),
            'risk_level': forms.Select(attrs={'class': 'form-select'}),
            'rollback_plan': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Describe the rollback plan'}),
            'customer_consent_approver': forms.Select(attrs={'class': 'form-select'}),
            'it_head_approver': forms.Select(attrs={'class': 'form-select'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Set queryset for implement_by to show all users
        self.fields['implement_by'].queryset = User.objects.all()
        
        # Filter approvers by role using UserProfile
        try:
            customer_consent_users = User.objects.filter(profile__role='customer_consent')
            it_head_users = User.objects.filter(profile__role='it_head')
        except:
            # Fallback if profiles don't exist
            customer_consent_users = User.objects.filter(is_staff=True)
            it_head_users = User.objects.filter(is_staff=True)
        
        self.fields['customer_consent_approver'].queryset = customer_consent_users
        self.fields['it_head_approver'].queryset = it_head_users
        
        # Make IT head approver required only for major changes
        if self.instance and self.instance.change_impact == 'major':
            self.fields['it_head_approver'].required = True
        else:
            self.fields['it_head_approver'].required = False

class ApprovalForm(forms.ModelForm):
    class Meta:
        model = Approval
        fields = ['status', 'comments', 'rejection_reason']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'}),
            'comments': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Add your comments here'}),
            'rejection_reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Please provide reason for rejection (required when rejecting)'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Remove 'pending' from choices for approval form
        self.fields['status'].choices = [
            ('approved', 'Approved'),
            ('rejected', 'Rejected'),
        ]
    
    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        rejection_reason = cleaned_data.get('rejection_reason')
        
        if status == 'rejected' and not rejection_reason:
            raise forms.ValidationError('Rejection reason is required when rejecting a change request.')
        
        return cleaned_data
