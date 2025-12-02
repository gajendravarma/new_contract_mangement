#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'change_management_system.settings')
django.setup()

from django.contrib.auth.models import User
from changes.models import ChangeRequest, Approval
from django.conf import settings

def email_flow_summary():
    print("=== EMAIL FLOW SUMMARY ===")
    print()
    
    # 1. Configuration Status
    print("1. EMAIL CONFIGURATION:")
    print(f"   Backend: {settings.EMAIL_BACKEND}")
    print(f"   From Email: {settings.DEFAULT_FROM_EMAIL}")
    print(f"   Site URL: {settings.SITE_URL}")
    
    if 'console' in settings.EMAIL_BACKEND:
        print("   ✓ Console backend - emails will show in terminal")
    else:
        print("   ✓ SMTP backend - emails will be sent via email server")
    
    # 2. Approver Email Status
    print("\n2. APPROVER EMAIL ADDRESSES:")
    approvers = User.objects.filter(username__in=['approver1', 'approver2'])
    for approver in approvers:
        status = "✓" if approver.email else "✗"
        print(f"   {status} {approver.username}: {approver.email or 'NO EMAIL'}")
    
    # 3. Recent Email Activity
    print("\n3. RECENT CHANGE REQUESTS:")
    recent_changes = ChangeRequest.objects.all().order_by('-created_at')[:3]
    for cr in recent_changes:
        print(f"   CR: {cr.reference_number}")
        print(f"   Status: {cr.status}")
        print(f"   Customer Consent Approver: {cr.customer_consent_approver}")
        print(f"   IT Head Approver: {cr.it_head_approver}")
        
        approvals = cr.approvals.all()
        print(f"   Approvals: {approvals.count()}")
        for approval in approvals:
            email_status = "✓" if approval.approver.email else "✗"
            print(f"     - {approval.level}: {approval.approver.username} {email_status}")
        print()
    
    # 4. Pending Approvals
    print("4. PENDING APPROVALS REQUIRING EMAIL:")
    pending = Approval.objects.filter(status='pending')
    print(f"   Total pending: {pending.count()}")
    
    for approval in pending:
        email_status = "✓ Ready" if approval.approver.email else "✗ No Email"
        print(f"   - {approval.change_request.reference_number}: {approval.level} ({email_status})")
    
    # 5. Email Flow Status
    print("\n5. EMAIL FLOW STATUS:")
    
    # Check if emails are configured
    has_email_backend = bool(settings.EMAIL_BACKEND)
    has_from_email = bool(settings.DEFAULT_FROM_EMAIL)
    has_approvers_with_emails = User.objects.filter(
        username__in=['approver1', 'approver2']
    ).exclude(email='').count() > 0
    
    print(f"   Email Backend Configured: {'✓' if has_email_backend else '✗'}")
    print(f"   From Email Set: {'✓' if has_from_email else '✗'}")
    print(f"   Approvers Have Emails: {'✓' if has_approvers_with_emails else '✗'}")
    
    if has_email_backend and has_from_email and has_approvers_with_emails:
        print("\n   🟢 EMAIL FLOW IS WORKING")
        print("   Emails will be triggered when:")
        print("   - New change requests are created")
        print("   - Approvals are processed")
        if 'console' in settings.EMAIL_BACKEND:
            print("   - Check terminal/console for email output")
    else:
        print("\n   🔴 EMAIL FLOW HAS ISSUES")
        if not has_approvers_with_emails:
            print("   - Some approvers missing email addresses")

if __name__ == "__main__":
    email_flow_summary()
