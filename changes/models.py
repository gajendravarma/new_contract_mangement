from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse
import uuid

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('requester', 'Requester'),
        ('customer_consent', 'Customer Consent Approval'),
        ('it_head', 'IT Head Approval'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=30, choices=ROLE_CHOICES, default='requester')
    
    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

class ChangeRequest(models.Model):
    IMPACT_CHOICES = [
        ('minor', 'Minor'),
        ('major', 'Major'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('customer_consent_approved', 'Customer Consent Approved'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
    ]
    
    TYPE_CHOICES = [
        ('standard', 'Standard'),
        ('emergency', 'Emergency'),
        ('normal', 'Normal'),
    ]
    
    RISK_LEVEL_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    DOWNTIME_CHOICES = [
        ('no', 'No'),
        ('yes', 'Yes'),
    ]
    
    SITE_CHOICES = [
        ('CGL', 'CGL'),
        ('Market-xcel', 'Market-xcel'),
        ('Aiqmen', 'Aiqmen'),
        ('Dignitive', 'Dignitive'),
        ('Wepsol', 'Wepsol'),
        ('FICC', 'FICC'),
    ]
    
    APPLICATION_SYSTEM_CHOICES = [
        ('on-prime', 'On-Prime'),
        ('cloud', 'Cloud'),
    ]
    
    CATEGORY_CHOICES = [
        ('hardware', 'Hardware'),
        ('network', 'Network'),
        ('configuration', 'Configuration'),
        ('security', 'Security'),
        ('infrastructure', 'Infrastructure'),
        ('application', 'Application'),
        ('policy', 'Policy'),
    ]
    
    REQUESTED_BY_CHOICES = [
        ('person', 'Person'),
        ('department', 'Department'),
    ]
    
    # Basic Information
    reference_number = models.CharField(max_length=20, unique=True, blank=True)
    application_system = models.CharField(max_length=20, choices=APPLICATION_SYSTEM_CHOICES, default='on-prime')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='application')
    current_access_level = models.CharField(max_length=100, blank=True)
    requested_access_level = models.CharField(max_length=100)
    site = models.CharField(max_length=50, choices=SITE_CHOICES, default="Wepsol", help_text="Client site")
    expected_completion_date = models.DateField(null=True, blank=True, help_text="Expected completion date for the change")
    document_attachment = models.FileField(upload_to='change_documents/', blank=True, null=True, help_text="Upload supporting documents")
    requested_by = models.CharField(max_length=20, choices=REQUESTED_BY_CHOICES, default='person', help_text="Requested by person or department")
    
    # Request Details
    implement_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='implementing_changes', help_text="Who will implement this change")
    raised_date = models.DateField(help_text="Date when the change request was raised")
    initiated_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='initiated_changes')
    change_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='standard')
    downtime_requirements = models.CharField(max_length=3, choices=DOWNTIME_CHOICES, default='no', help_text="Does this change require downtime?")
    deployment_details = models.TextField(default="To be defined", help_text="Detailed deployment steps and procedures")
    
    # Change Description
    reason_for_change = models.TextField()
    change_impact = models.CharField(max_length=10, choices=IMPACT_CHOICES)
    change_impact_description = models.TextField()
    
    # Risk Assessment
    risk_level = models.CharField(max_length=10, choices=RISK_LEVEL_CHOICES, default='low')
    rollback_plan = models.TextField()
    
    # Status and Approval
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='pending')
    customer_consent_approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='customer_consent_approvals')
    it_head_approver = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='it_head_approvals')
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def save(self, *args, **kwargs):
        if not self.reference_number:
            # Generate reference number with timestamp and random string
            import time
            timestamp = str(int(time.time()))[-6:]  # Last 6 digits of timestamp
            random_part = uuid.uuid4().hex[:4].upper()
            self.reference_number = f"CR{timestamp}{random_part}"
        super().save(*args, **kwargs)
    
    def get_absolute_url(self):
        return reverse('change_detail', kwargs={'pk': self.pk})
    
    def __str__(self):
        return f"{self.reference_number} - {self.application_system}"
    
    class Meta:
        ordering = ['-created_at']

class Approval(models.Model):
    APPROVAL_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    LEVEL_CHOICES = [
        ('customer_consent', 'Customer Consent Approval'),
        ('it_head', 'IT Head Approval'),
    ]
    
    change_request = models.ForeignKey(ChangeRequest, on_delete=models.CASCADE, related_name='approvals')
    approver = models.ForeignKey(User, on_delete=models.CASCADE)
    level = models.CharField(max_length=25, choices=LEVEL_CHOICES)
    status = models.CharField(max_length=10, choices=APPROVAL_CHOICES, default='pending')
    comments = models.TextField(blank=True)
    rejection_reason = models.TextField(blank=True, help_text="Required when rejecting a change request")
    approval_token = models.UUIDField(default=uuid.uuid4, unique=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def get_approval_url(self):
        return reverse('approve_change', kwargs={'token': self.approval_token})
    
    def __str__(self):
        return f"{self.change_request.reference_number} - {self.level} - {self.status}"
    
    class Meta:
        unique_together = ['change_request', 'level']
        ordering = ['level', 'created_at']
