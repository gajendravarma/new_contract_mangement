#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'change_management_system.settings')
django.setup()

from django.shortcuts import render
from django.contrib.auth.models import User
from changes.models import ChangeRequest
from django.http import HttpResponse

def create_simple_test():
    print("=== CREATING SIMPLE DASHBOARD TEST ===")
    
    # Create a simple test view file
    test_view_content = '''
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from changes.models import ChangeRequest

@login_required
def test_dashboard(request):
    user = request.user
    
    # Simple logic for requester
    try:
        user_role = user.profile.role
    except:
        user_role = 'requester'
    
    is_requester = user_role == 'requester' and not user.is_superuser
    
    if is_requester:
        user_requests = ChangeRequest.objects.filter(initiated_by=user)
        user_stats = {
            'total': user_requests.count(),
            'pending': user_requests.filter(status='pending').count(),
            'completed': user_requests.filter(status='completed').count(),
        }
        
        context = {
            'is_requester': True,
            'user_stats': user_stats,
            'user_requests': user_requests.order_by('-created_at')[:10],
        }
    else:
        context = {'is_requester': False}
    
    return render(request, 'changes/dashboard.html', context)
'''
    
    with open('/root/change_management/test_dashboard_view.py', 'w') as f:
        f.write(test_view_content)
    
    print("✅ Created test dashboard view")
    
    # Test the requester data directly
    requester = User.objects.get(username='requester')
    requests = ChangeRequest.objects.filter(initiated_by=requester)
    
    print(f"Requester has {requests.count()} requests:")
    for req in requests:
        print(f"  - {req.reference_number}: {req.status}")

if __name__ == "__main__":
    create_simple_test()
