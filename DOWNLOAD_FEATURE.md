# Change Management Form Download Feature

## Overview
The change management system now supports downloading approved change requests in both PDF and Word document formats. This feature allows users to generate professional documents containing all change request details including approval information.

## Features

### PDF Download
- Professional PDF format with company branding
- Includes all change request details
- Shows approval status and history
- Optimized for printing and archiving

### Word Document Download
- Microsoft Word compatible format (.docx)
- Editable document format
- Structured layout with tables
- Professional formatting

## Access Control
Users can download change request documents if they meet any of the following criteria:
- They are the initiator of the change request
- They are an approver for the change request
- The change request status is 'approved' or 'completed'

## Document Contents
Both PDF and Word documents include:

### Basic Information
- Reference Number
- Application/System
- Site
- Access Levels (Current and Requested)
- Initiator and Implementer details
- Raised Date
- Change Type
- Downtime Requirements

### Change Details
- Reason for Change
- Change Impact and Description
- Deployment Details

### Risk Assessment
- Risk Level
- Rollback Plan

### Approval Status
- Overall Status
- Creation and Update Timestamps
- Detailed approval history with:
  - Approval Level
  - Approver Name
  - Status (Approved/Rejected/Pending)
  - Approval Date
  - Comments

## Usage

### From Change Detail Page
1. Navigate to a change request detail page
2. In the Actions sidebar, click either:
   - "Download PDF" for PDF format
   - "Download Word" for Word format

### From Change List Page
1. Navigate to the change list
2. For eligible change requests, click the download dropdown
3. Select either PDF or Word format

## Technical Implementation

### Dependencies
- `reportlab==4.0.4` - PDF generation
- `python-docx==0.8.11` - Word document generation
- `lxml>=2.3.2` - XML processing for Word documents

### File Structure
- `changes/pdf_generator.py` - PDF generation logic
- `changes/docx_generator.py` - Word document generation logic
- Updated views and URLs for download endpoints

### URLs
- `/change/<id>/download/pdf/` - PDF download
- `/change/<id>/download/docx/` - Word document download

## Error Handling
- Permission checks ensure only authorized users can download
- Graceful error handling with user-friendly messages
- Fallback handling for missing data fields

## Customization
The document templates can be customized by modifying:
- Company logo and branding in the generators
- Document layout and styling
- Additional fields or sections as needed

## Security
- All downloads require user authentication
- Permission checks prevent unauthorized access
- No sensitive information is exposed in URLs
