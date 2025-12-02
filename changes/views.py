from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.urls import reverse
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from .models import ChangeRequest, Approval
from .forms import ChangeRequestForm, ApprovalForm
from .azure_email import AzureEmailService
from .pdf_generator import ChangeRequestPDFGenerator
from .docx_generator import ChangeRequestDocxGenerator

def login_view(request):
    """Custom login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'registration/login.html')

@login_required
def dashboard(request):
    """Dashboard showing different content based on user role"""
    user = request.user
    
    # Get user role from profile
    try:
        user_role = user.profile.role
    except:
        user_role = 'requester'  # Default if no profile
    
    # Determine user permissions based on role
    is_admin = user.is_superuser
    is_requester = user_role == 'requester' and not is_admin  # Admin should not be treated as requester
    is_customer_consent = user_role == 'customer_consent'
    is_it_head = user_role == 'it_head'
    is_approver = is_customer_consent or is_it_head
    
    context = {
        'is_admin': is_admin,
        'is_requester': is_requester,
        'is_approver': is_approver,
        'is_customer_consent': is_customer_consent,
        'is_it_head': is_it_head,
        'user_role': user_role,
    }
    
    if is_admin:
        # Admin: System overview with detailed request information
        total_requests = ChangeRequest.objects.count()
        pending_requests = ChangeRequest.objects.filter(status='pending').count()
        
        # Count requests that have passed through each approval stage
        customer_consent_approved = ChangeRequest.objects.filter(
            status='customer_consent_approved'
        ).count()
        
        completed_requests = ChangeRequest.objects.filter(status='completed').count()
        rejected_requests = ChangeRequest.objects.filter(status='rejected').count()
        
        # Get all requests with pending approval information
        all_requests = ChangeRequest.objects.all().order_by('-created_at')
        
        # Add pending with information for each request
        for change_req in all_requests:
            if change_req.status == 'pending':
                # Find who needs to approve first
                pending_approval = change_req.approvals.filter(status='pending').first()
                if pending_approval:
                    change_req.pending_with = f"{pending_approval.approver.username} ({pending_approval.get_level_display()})"
                else:
                    # Show the actual customer consent approver username
                    if change_req.customer_consent_approver:
                        change_req.pending_with = f"{change_req.customer_consent_approver.username} (Customer Consent Approval)"
                    else:
                        change_req.pending_with = "Customer Consent Approver"
            elif change_req.status == 'customer_consent_approved':
                # For major changes, pending with IT Head
                if change_req.change_impact == 'major':
                    it_approval = change_req.approvals.filter(level='it_head', status='pending').first()
                    if it_approval:
                        change_req.pending_with = f"{it_approval.approver.username} (IT Head Approval)"
                    else:
                        if change_req.it_head_approver:
                            change_req.pending_with = f"{change_req.it_head_approver.username} (IT Head Approval)"
                        else:
                            change_req.pending_with = "IT Head Approver"
                else:
                    change_req.pending_with = "None - Should be completed"
            else:
                change_req.pending_with = "None"
        
        context.update({
            'global_stats': {
                'total': total_requests,
                'pending': pending_requests,
                'customer_consent_approved': customer_consent_approved,
                'completed': completed_requests,
                'rejected': rejected_requests,
            },
            'all_requests': all_requests[:20],  # Show latest 20 requests
        })
        
    elif is_approver:
        # Approvers: Only pending approvals and system overview
        pending_approvals = Approval.objects.filter(
            approver=user,
            status='pending'
        ).select_related('change_request')
        
        total_requests = ChangeRequest.objects.count()
        pending_requests = ChangeRequest.objects.filter(status='pending').count()
        
        # Count requests that have passed through each approval stage
        customer_consent_approved = ChangeRequest.objects.filter(
            status='customer_consent_approved'
        ).count()
        
        completed_requests = ChangeRequest.objects.filter(status='completed').count()
        rejected_requests = ChangeRequest.objects.filter(status='rejected').count()
        
        context.update({
            'pending_approvals': pending_approvals,
            'pending_count': pending_approvals.count(),
            'global_stats': {
                'total': total_requests,
                'pending': pending_requests,
                'customer_consent_approved': customer_consent_approved,
                'completed': completed_requests,
                'rejected': rejected_requests,
            },
        })
        
    else:
        # Requesters: Only their own statistics, no system overview
        user_requests = ChangeRequest.objects.filter(initiated_by=user)
        
        user_total = user_requests.count()
        user_pending = user_requests.filter(status='pending').count()
        
        # Count user requests that have passed through each approval stage
        user_customer_consent_approved = user_requests.filter(
            status='customer_consent_approved'
        ).count()
        
        user_rejected = user_requests.filter(status='rejected').count()
        user_completed = user_requests.filter(status='completed').count()
        
        # DEBUG: Print to console
                        
        context.update({
            'user_requests': user_requests.order_by('-created_at')[:10],
            'user_stats': {
                'total': user_total,
                'pending': user_pending,
                'customer_consent_approved': user_customer_consent_approved,
                'rejected': user_rejected,
                'completed': user_completed,
            }
        })
    
    
    # DEBUG: Print full context before rendering
        
    return render(request, 'changes/dashboard.html', context)

@login_required
def create_change_request(request):
    """Create a new change request - only for requesters"""
    user = request.user
    
    # Check user role from profile
    try:
        user_role = user.profile.role
    except:
        user_role = 'requester'
    
    # Only requesters can create change requests (not admin or other roles)
    if user_role != 'requester' or user.is_superuser:
        messages.error(request, 'Only requester users can create change requests.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ChangeRequestForm(request.POST, request.FILES)
        if form.is_valid():
            change_request = form.save(commit=False)
            change_request.initiated_by = request.user
            change_request.save()
            
            # Create approval records
            create_approval_records(change_request)
            
            # Send notification emails
            send_approval_notifications(change_request)
            
            messages.success(request, f'Change request {change_request.reference_number} created successfully!')
            return redirect('change_detail', pk=change_request.pk)
    else:
        form = ChangeRequestForm()
    
    from datetime import date
    context = {
        'form': form,
        'today': date.today().strftime('%Y-%m-%d')
    }
    return render(request, 'changes/create_request.html', context)

def create_approval_records(change_request):
    """Create approval records based on change impact"""
    print(f"Creating approval records for: {change_request.reference_number}")
    
    # Always create Customer Consent Approval (first level)
    if change_request.customer_consent_approver:
        approval = Approval.objects.create(
            change_request=change_request,
            approver=change_request.customer_consent_approver,
            level='customer_consent'
        )
        print(f"Created customer consent approval: {approval.id}")
    
    # Create IT Head approval for major changes (second level)
    if change_request.change_impact == 'major' and change_request.it_head_approver:
        approval = Approval.objects.create(
            change_request=change_request,
            approver=change_request.it_head_approver,
            level='it_head'
        )
        print(f"Created IT head approval: {approval.id}")
    elif change_request.change_impact == 'major':
        print("Major change but no IT head approver selected")

def send_approval_notifications(change_request):
    """Send email notifications to approvers"""
    print(f"Sending notifications for change request: {change_request.reference_number}")
    
    # Send notification to first approver (Customer Consent)
    customer_consent_approval = change_request.approvals.filter(level='customer_consent').first()
    if customer_consent_approval:
        print(f"Found customer consent approval for: {customer_consent_approval.approver.username}")
        send_approval_email(customer_consent_approval)
    else:
        print("No customer consent approval found")

def send_approval_email(approval):
    """Send approval email with link using Azure Graph API"""
    print(f"Attempting to send email for approval: {approval.id}")
    print(f"Approver: {approval.approver.username}")
    print(f"Approver email: {approval.approver.email}")
    
    approval_url = f"{settings.SITE_URL}{approval.get_approval_url()}"
    
    # Use the actual approver's email
    recipient_email = approval.approver.email
    approver_name = approval.approver.get_full_name() or approval.approver.username
    
    if not recipient_email:
        print(f"No email address found for approver: {approver_name}")
        return
    
    subject = f'Change Request Approval Required - {approval.change_request.reference_number}'
    message = f"""Dear {approver_name},

A new change request requires your approval:

Reference: {approval.change_request.reference_number}
Application/System: {approval.change_request.application_system}
Requested by: {approval.change_request.initiated_by.get_full_name() or approval.change_request.initiated_by.username}
Impact: {approval.change_request.get_change_impact_display()}

Reason: {approval.change_request.reason_for_change}

Please click the link below to review and approve:
{approval_url}

Best regards,
Change Management System"""
    
    print(f"Sending email to: {recipient_email}")
    print(f"Subject: {subject}")
    
    try:
        azure_email = AzureEmailService()
        success = azure_email.send_email(recipient_email, subject, message)
        if success:
            print(f"Email sent successfully to {recipient_email}")
        else:
            print(f"Failed to send email to {recipient_email}")
    except Exception as e:
        print(f"Failed to send email: {e}")
        # Fallback to console backend
        try:
            send_mail(
                subject,
                message,
                settings.DEFAULT_FROM_EMAIL,
                [recipient_email],
                fail_silently=False,
            )
            print(f"Fallback email sent successfully to {recipient_email}")
        except Exception as fallback_error:
            print(f"Fallback email also failed: {fallback_error}")

@login_required
def change_detail(request, pk):
    """View change request details"""
    change_request = get_object_or_404(ChangeRequest, pk=pk)
    approvals = change_request.approvals.all().order_by('level')
    
    context = {
        'change_request': change_request,
        'approvals': approvals,
        'can_edit': request.user == change_request.initiated_by and change_request.status == 'pending',
    }
    return render(request, 'changes/change_detail.html', context)

def approve_change(request, token):
    """Approve change request via email link"""
    approval = get_object_or_404(Approval, approval_token=token)
    
    # Check if this approval can be processed (sequential approval enforcement)
    if not can_approve(approval):
        if approval.level == 'it_head':
            messages.error(request, 'This IT Head approval cannot be processed yet. Customer Consent approval must be completed first.')
        else:
            messages.error(request, 'This approval cannot be processed yet. Previous approvals must be completed first.')
        return redirect('approval_success')
    
    if request.method == 'POST':
        form = ApprovalForm(request.POST, instance=approval)
        if form.is_valid():
            approval = form.save(commit=False)
            approval.approved_at = timezone.now()
            approval.save()
            
            # Update change request status
            update_change_request_status(approval.change_request)
            
            messages.success(request, 'Your approval has been recorded successfully!')
            return redirect('approval_success')
    else:
        form = ApprovalForm(instance=approval)
    
    context = {
        'approval': approval,
        'form': form,
        'change_request': approval.change_request,
    }
    return render(request, 'changes/approve_change.html', context)

def can_approve(approval):
    """Check if this approval can be processed based on sequential workflow"""
    change_request = approval.change_request
    approvals = change_request.approvals.all()
    
    if approval.level == 'customer_consent':
        # Customer consent can always approve first
        return True
    elif approval.level == 'it_head':
        # IT head can only approve after customer consent (for major changes)
        customer_consent = approvals.filter(level='customer_consent').first()
        return customer_consent and customer_consent.status == 'approved'
    
    return False

def update_change_request_status(change_request):
    """Update change request status based on approvals"""
    approvals = change_request.approvals.all()
    print(f"Updating status for {change_request.reference_number}")
    
    # Check if any approval is rejected
    if approvals.filter(status='rejected').exists():
        change_request.status = 'rejected'
        change_request.save()
        print(f"Status set to rejected")
        return
    
    customer_consent_approval = approvals.filter(level='customer_consent').first()
    it_head_approval = approvals.filter(level='it_head').first()
    
    print(f"Customer consent: {customer_consent_approval.status if customer_consent_approval else 'None'}")
    print(f"IT head: {it_head_approval.status if it_head_approval else 'None'}")
    
    if change_request.change_impact == 'minor':
        # Minor changes: Customer Consent -> Completed
        if customer_consent_approval and customer_consent_approval.status == 'approved':
            change_request.status = 'completed'
            print("Minor change completed - customer consent approved")
        else:
            change_request.status = 'pending'
            print("Minor change - waiting for customer consent")
    else:
        # Major changes: Customer Consent -> IT Head -> Completed
        if customer_consent_approval and customer_consent_approval.status == 'approved':
            if it_head_approval and it_head_approval.status == 'approved':
                change_request.status = 'completed'
                print("Major change completed - all approvals done")
            else:
                change_request.status = 'customer_consent_approved'
                # Send notification to IT head if pending
                if it_head_approval and it_head_approval.status == 'pending':
                    send_approval_email(it_head_approval)
                print("Major change - waiting for IT head approval")
        else:
            change_request.status = 'pending'
            print("Major change - waiting for customer consent")
    
    change_request.save()
    print(f"Final status: {change_request.status}")

def approval_success(request):
    """Success page after approval"""
    return render(request, 'changes/approval_success.html')

@login_required
def change_list(request):
    """List all change requests"""
    changes = ChangeRequest.objects.all()
    
    # Filter by status if provided
    status_filter = request.GET.get('status')
    if status_filter:
        changes = changes.filter(status=status_filter)
    
    # Filter by user's own requests if requested
    my_requests = request.GET.get('my_requests')
    if my_requests:
        changes = changes.filter(initiated_by=request.user)
    
    context = {
        'changes': changes,
        'status_filter': status_filter,
        'my_requests': my_requests,
    }
    return render(request, 'changes/change_list.html', context)

@login_required
def my_approvals(request):
    """List user's pending approvals - only for approvers"""
    user = request.user
    
    # Check user role from profile
    try:
        user_role = user.profile.role
    except:
        user_role = 'requester'
    
    is_approver = user_role in ['customer_consent', 'it_head']
    
    # Only approvers should access this page
    if not is_approver and not user.is_superuser:
        messages.info(request, 'This page is only available for approvers.')
        return redirect('dashboard')
    
    approvals = Approval.objects.filter(
        approver=request.user
    ).select_related('change_request').order_by('-created_at')
    
    # Calculate statistics
    total_approvals = approvals.count()
    pending_approvals = approvals.filter(status='pending').count()
    approved_count = approvals.filter(status='approved').count()
    rejected_count = approvals.filter(status='rejected').count()
    
    context = {
        'approvals': approvals,
        'user_role': user_role,
        'stats': {
            'total': total_approvals,
            'pending': pending_approvals,
            'approved': approved_count,
            'rejected': rejected_count,
        }
    }
    return render(request, 'changes/my_approvals.html', context)

@login_required
def download_change_pdf(request, pk):
    """Download change request as PDF"""
    change_request = get_object_or_404(ChangeRequest, pk=pk)
    
    # Check if user has permission to download
    # Allow if user is the initiator, approver, or if change is approved
    can_download = (
        request.user == change_request.initiated_by or
        change_request.approvals.filter(approver=request.user).exists() or
        change_request.status in ['approved', 'completed']
    )
    
    if not can_download:
        messages.error(request, 'You do not have permission to download this change request.')
        return redirect('change_detail', pk=pk)
    
    try:
        # Generate PDF
        pdf_generator = ChangeRequestPDFGenerator()
        pdf_content = pdf_generator.generate_pdf(change_request)
        
        # Create response
        response = HttpResponse(pdf_content, content_type='application/pdf')
        filename = f"Change_Request_{change_request.reference_number}.pdf"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except Exception as e:
        messages.error(request, f'Error generating PDF: {str(e)}')
        return redirect('change_detail', pk=pk)

@login_required
def download_change_docx(request, pk):
    """Download change request as Word document"""
    change_request = get_object_or_404(ChangeRequest, pk=pk)
    
    # Check if user has permission to download
    can_download = (
        request.user == change_request.initiated_by or
        change_request.approvals.filter(approver=request.user).exists() or
        change_request.status in ['approved', 'completed']
    )
    
    if not can_download:
        messages.error(request, 'You do not have permission to download this change request.')
        return redirect('change_detail', pk=pk)
    
    try:
        # Generate Word document
        docx_generator = ChangeRequestDocxGenerator()
        docx_content = docx_generator.generate_docx(change_request)
        
        # Create response
        response = HttpResponse(
            docx_content, 
            content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        )
        filename = f"Change_Request_{change_request.reference_number}.docx"
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        
        return response
        
    except Exception as e:
        messages.error(request, f'Error generating Word document: {str(e)}')
        return redirect('change_detail', pk=pk)

@login_required
def create_user(request):
    """Create new requester user - only accessible by admin"""
    if not request.user.is_superuser:
        messages.error(request, 'Only administrators can create new users.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        
        if not all([username, email, password]):
            messages.error(request, 'Username, email, and password are required.')
            return render(request, 'changes/create_user.html')
        
        try:
            # Check if username already exists
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists.')
                return render(request, 'changes/create_user.html')
            
            # Create the user
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name or '',
                last_name=last_name or ''
            )
            
            messages.success(request, f'User "{username}" created successfully as a requester.')
            return redirect('dashboard')
            
        except Exception as e:
            messages.error(request, f'Error creating user: {str(e)}')
    
    return render(request, 'changes/create_user.html')


@login_required
def test_dashboard_view(request):
    """Test dashboard view"""
    user = request.user
    
    try:
        user_role = user.profile.role
    except:
        user_role = 'requester'
    
    is_requester = user_role == 'requester' and not user.is_superuser
    
    context = {
        'is_requester': is_requester,
        'user_role': user_role,
    }
    
    if is_requester:
        user_requests = ChangeRequest.objects.filter(initiated_by=user)
        
        context.update({
            'user_stats': {
                'total': user_requests.count(),
                'pending': user_requests.filter(status='pending').count(),
                'completed': user_requests.filter(status='completed').count(),
            },
            'user_requests': user_requests.order_by('-created_at')[:5],
        })
    
    return render(request, 'changes/test_dashboard.html', context)
