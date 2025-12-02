def user_role(request):
    """Add user role to template context"""
    if request.user.is_authenticated:
        try:
            user_role = request.user.profile.role
        except:
            user_role = 'requester'
        
        # Admin users should not be treated as requesters
        is_requester = user_role == 'requester' and not request.user.is_superuser
        
        return {
            'user_role': user_role,
            'is_requester': is_requester,
        }
    return {}
