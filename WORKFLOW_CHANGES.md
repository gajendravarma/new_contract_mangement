# Change Management Workflow Updates

## Summary of Changes

The Customer Business Head role has been removed from the system, and the approval workflow has been simplified.

## New Approval Workflow

### Minor Impact Changes
- **Step 1**: Customer Consent Approval → **Completed**

### Major Impact Changes  
- **Step 1**: Customer Consent Approval
- **Step 2**: IT Head Approval → **Completed**

## Changes Made

### 1. Models Updated (`changes/models.py`)
- Removed `customer_business_head` from `UserProfile.ROLE_CHOICES`
- Removed `customer_business_approved` from `ChangeRequest.STATUS_CHOICES`
- Removed `customer_business_head_approver` field from `ChangeRequest`
- Removed `customer_business_head` from `Approval.LEVEL_CHOICES`

### 2. Forms Updated (`changes/forms.py`)
- Removed `customer_business_head_approver` field from form
- Updated form initialization to only query customer_consent and it_head users

### 3. Views Updated (`changes/views.py`)
- Removed customer business head role checks
- Updated dashboard statistics to remove business head metrics
- Simplified approval workflow logic:
  - Minor changes: Customer Consent → Completed
  - Major changes: Customer Consent → IT Head → Completed
- Updated `can_approve()` function to remove business head logic
- Updated `update_change_request_status()` function for new workflow

### 4. Templates Updated
- **Dashboard** (`templates/changes/dashboard.html`): Updated statistics display
- **Create Request** (`templates/changes/create_request.html`): Removed customer business head approver field

### 5. Database Migration
- Created migration `0009_remove_changerequest_customer_business_head_approver_and_more.py`
- Removed customer_business_head_approver field
- Updated choice fields

### 6. User Roles Updated
- `approver2` user changed from Customer Business Head to IT Head
- Cleaned up any existing users with old `customer_business_head` role

## Current User Roles

| Username | Role | Description |
|----------|------|-------------|
| admin | Requester | Can create change requests |
| approver1 | Customer Consent Approval | First level approver |
| approver2 | IT Head Approval | Second level approver (for major changes) |
| requester | Requester | Can create change requests |

## Testing

The new workflow has been tested and verified:
- Minor changes require only Customer Consent approval
- Major changes require both Customer Consent and IT Head approval
- No Customer Business Head approvals exist in the system
- All old customer_business_head approval records have been cleaned up

## Benefits

1. **Simplified Workflow**: Reduced approval steps for faster processing
2. **Clear Separation**: Customer Consent for business approval, IT Head for technical approval
3. **Efficient Processing**: Major changes go directly from Customer Consent to IT Head
4. **Maintained Security**: Still requires appropriate approvals based on impact level
