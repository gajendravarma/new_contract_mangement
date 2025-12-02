# Change Management System

A comprehensive Django-based change management system with multi-level approval workflow, email notifications, and modern UI design.

## Features

### Core Functionality
- **Change Request Creation**: Users can create detailed change requests with all necessary information
- **Multi-level Approval Workflow**: 
  - Minor changes: Single level approval
  - Major changes: Two level approval (First + Second level approvers)
- **Email Notifications**: Automatic email notifications with approval links
- **Web & Email Approval**: Approvers can approve via web interface or email links
- **Status Tracking**: Real-time status updates and approval history
- **Risk Assessment**: Built-in risk level categorization
- **Rollback Planning**: Mandatory rollback plans for all changes

### User Interface
- **Modern Responsive Design**: Bootstrap 5 with custom styling
- **Dashboard**: Comprehensive overview with statistics and quick actions
- **Interactive Forms**: Dynamic form behavior based on change impact
- **Status Badges**: Visual status indicators throughout the system
- **Timeline View**: Approval history with timeline visualization

### Technical Features
- **Django 4.2**: Latest stable Django framework
- **Database Models**: Comprehensive data modeling for change requests and approvals
- **Admin Interface**: Full Django admin integration
- **Security**: Built-in authentication and authorization
- **Email Integration**: Configurable email backend

## Installation & Setup

### Prerequisites
- Python 3.8+
- Virtual environment support

### Quick Start

1. **Activate Virtual Environment**:
   ```bash
   cd /root
   source change_management_env/bin/activate
   ```

2. **Navigate to Project**:
   ```bash
   cd change_management
   ```

3. **Run Development Server**:
   ```bash
   python manage.py runserver 0.0.0.0:8000
   ```

4. **Access the Application**:
   - Main Application: http://localhost:8000
   - Admin Panel: http://localhost:8000/admin

### Default Users

| Username | Password | Role | Email |
|----------|----------|------|-------|
| admin | admin123 | Superuser | admin@example.com |
| approver1 | pass123 | First Level Approver | approver1@example.com |
| approver2 | pass123 | Second Level Approver | approver2@example.com |
| requester | pass123 | Regular User | requester@example.com |

## Usage Guide

### Creating a Change Request

1. **Login** to the system
2. **Navigate** to "New Request" from the navigation menu
3. **Fill out the form** with all required information:
   - Basic Information (Application, Access Levels, etc.)
   - Change Details (Type, Impact, Description)
   - Risk Assessment (Risk Level, Rollback Plan)
   - Approvers (First Level required, Second Level for Major changes)
4. **Submit** the request

### Approval Process

#### For Minor Impact Changes:
1. First Level Approver receives email notification
2. Approver reviews and approves/rejects
3. Status updates to "Approved" or "Rejected"

#### For Major Impact Changes:
1. First Level Approver receives email notification
2. After first approval, Second Level Approver receives notification
3. Both approvals required for final "Approved" status

### Email Approval Links

Approvers receive emails with direct links to review and approve changes:
- **Secure tokens**: Each approval link contains a unique, secure token
- **One-click access**: Direct access to approval form
- **Web interface**: Full change details available for review

## System Architecture

### Models
- **ChangeRequest**: Core model storing all change information
- **Approval**: Tracks individual approval steps and status

### Views
- **Dashboard**: Overview and statistics
- **Create Request**: Form-based request creation
- **Change Detail**: Comprehensive change information
- **Approval Interface**: Secure approval processing
- **List Views**: Filterable change and approval lists

### Email System
- **Console Backend**: Development-friendly email output
- **Configurable**: Easy to switch to SMTP for production
- **Template-based**: Rich HTML email templates

## Configuration

### Email Settings (settings.py)
```python
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'  # Development
# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'  # Production
DEFAULT_FROM_EMAIL = 'noreply@changemanagement.com'
SITE_URL = 'http://localhost:8000'
```

### Database
- **Default**: SQLite (development)
- **Production**: Easily configurable for PostgreSQL/MySQL

## API Endpoints

| URL | View | Description |
|-----|------|-------------|
| `/` | Dashboard | Main dashboard |
| `/changes/create/` | Create Request | New change request form |
| `/changes/change/<id>/` | Change Detail | View change details |
| `/changes/list/` | Change List | All change requests |
| `/changes/my-approvals/` | My Approvals | User's pending approvals |
| `/changes/approve/<token>/` | Approve Change | Secure approval interface |

## Security Features

- **Authentication Required**: All views require login
- **Token-based Approval**: Secure UUID tokens for email approvals
- **Permission Checks**: Role-based access control
- **CSRF Protection**: Built-in Django CSRF protection
- **SQL Injection Protection**: Django ORM prevents SQL injection

## Customization

### Adding New Fields
1. Update models in `changes/models.py`
2. Create and run migrations
3. Update forms in `changes/forms.py`
4. Modify templates as needed

### Styling
- Custom CSS in `templates/base.html`
- Bootstrap 5 classes throughout templates
- Easily customizable color scheme via CSS variables

### Email Templates
- Modify email content in `changes/views.py`
- Add HTML email templates for richer formatting

## Production Deployment

### Environment Variables
Create a `.env` file with:
```
DEBUG=False
SECRET_KEY=your-secret-key
DATABASE_URL=your-database-url
EMAIL_HOST=your-smtp-host
EMAIL_PORT=587
EMAIL_HOST_USER=your-email
EMAIL_HOST_PASSWORD=your-password
```

### Static Files
```bash
python manage.py collectstatic
```

### Database Migration
```bash
python manage.py migrate
```

## Support & Maintenance

### Backup
Regular database backups recommended:
```bash
python manage.py dumpdata > backup.json
```

### Logs
Monitor Django logs for system health and debugging.

### Updates
Keep Django and dependencies updated for security patches.

---

**Built with Django 4.2 | Bootstrap 5 | Modern Web Standards**
