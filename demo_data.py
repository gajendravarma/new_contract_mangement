#!/usr/bin/env python
"""
Demo data creation script for Change Management System
Run this to create sample change requests for testing
"""

import os
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'change_management_system.settings')
django.setup()

from django.contrib.auth.models import User
from changes.models import ChangeRequest, Approval
from changes.views import create_approval_records

def create_demo_data():
    print("🎯 Creating demo change requests...")
    
    # Get users
    try:
        requester = User.objects.get(username='requester')
        approver1 = User.objects.get(username='approver1')
        approver2 = User.objects.get(username='approver2')
    except User.DoesNotExist:
        print("❌ Demo users not found. Please run the setup first.")
        return
    
    # Create sample change requests
    changes = [
        {
            'application_system': 'Azure Cloud Platform',
            'current_access_level': 'Read-Only',
            'requested_access_level': 'Admin',
            'implement_by': 'DevOps Team',
            'change_type': 'standard',
            'reason_for_change': 'Need admin access to manage Azure resources for the new project deployment. Current read-only access is insufficient for configuration changes.',
            'change_impact': 'minor',
            'change_impact_description': 'Will enable faster deployment and configuration of cloud resources. No impact on existing systems.',
            'risk_level': 'low',
            'rollback_plan': 'Remove admin privileges and revert to read-only access if any issues occur.',
            'first_level_approver': approver1,
        },
        {
            'application_system': 'Production Database Server',
            'current_access_level': 'Developer',
            'requested_access_level': 'DBA',
            'implement_by': 'Database Team',
            'change_type': 'emergency',
            'reason_for_change': 'Critical performance issues require immediate database optimization and index rebuilding on production server.',
            'change_impact': 'major',
            'change_impact_description': 'Will require brief downtime during maintenance window. Affects all production applications.',
            'risk_level': 'high',
            'rollback_plan': 'Restore database from backup taken before changes. Estimated rollback time: 2 hours.',
            'first_level_approver': approver1,
            'second_level_approver': approver2,
        },
        {
            'application_system': 'Customer Portal API',
            'current_access_level': 'None',
            'requested_access_level': 'API Developer',
            'implement_by': 'Frontend Team',
            'change_type': 'standard',
            'reason_for_change': 'New team member needs API access to integrate customer portal with mobile application.',
            'change_impact': 'minor',
            'change_impact_description': 'No impact on existing functionality. Only adds new integration capabilities.',
            'risk_level': 'low',
            'rollback_plan': 'Revoke API access and remove integration endpoints if needed.',
            'first_level_approver': approver1,
        }
    ]
    
    created_requests = []
    for change_data in changes:
        change_request = ChangeRequest.objects.create(
            initiated_by=requester,
            **change_data
        )
        create_approval_records(change_request)
        created_requests.append(change_request)
        print(f"✅ Created: {change_request.reference_number} - {change_request.application_system}")
    
    print(f"\n🎉 Successfully created {len(created_requests)} demo change requests!")
    print("\n📋 Demo Data Summary:")
    print("=" * 50)
    
    for cr in created_requests:
        print(f"📄 {cr.reference_number}")
        print(f"   System: {cr.application_system}")
        print(f"   Impact: {cr.get_change_impact_display()}")
        print(f"   Status: {cr.get_status_display()}")
        print(f"   Approvals needed: {cr.approvals.count()}")
        print()
    
    print("🚀 You can now test the approval workflow!")
    print("💡 Login as approver1 or approver2 to see pending approvals")

if __name__ == '__main__':
    create_demo_data()
