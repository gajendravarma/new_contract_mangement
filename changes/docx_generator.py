from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.shared import OxmlElement, qn
from io import BytesIO
import os
from django.conf import settings

class ChangeRequestDocxGenerator:
    def __init__(self):
        self.doc = Document()
        self.setup_document()
    
    def setup_document(self):
        """Setup document margins and styles"""
        sections = self.doc.sections
        for section in sections:
            section.top_margin = Inches(1)
            section.bottom_margin = Inches(1)
            section.left_margin = Inches(1)
            section.right_margin = Inches(1)
    
    def generate_docx(self, change_request):
        """Generate Word document for change request"""
        # Add header with logo placeholder
        self.add_header()
        
        # Add title
        title = self.doc.add_heading('CHANGE MANAGEMENT FORM', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Add sections
        self.add_basic_info(change_request)
        self.add_change_details(change_request)
        self.add_risk_assessment(change_request)
        self.add_approval_section(change_request)
        
        # Save to BytesIO
        buffer = BytesIO()
        self.doc.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()
    
    def add_header(self):
        """Add header with company info"""
        header_para = self.doc.add_paragraph()
        header_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = header_para.add_run('WEPSOL TECHNOLOGIES')
        run.font.size = Pt(16)
        run.bold = True
        
        # Add a line break
        self.doc.add_paragraph()
    
    def add_basic_info(self, change_request):
        """Add basic information section"""
        self.doc.add_heading('BASIC INFORMATION', level=1)
        
        # Create table for basic info
        table = self.doc.add_table(rows=10, cols=2)
        table.style = 'Table Grid'
        
        # Define the data
        data = [
            ('Reference Number:', change_request.reference_number),
            ('Application/System:', change_request.application_system),
            ('Site:', change_request.get_site_display()),
            ('Current Access Level:', change_request.current_access_level or 'N/A'),
            ('Requested Access Level:', change_request.requested_access_level),
            ('Initiated By:', change_request.initiated_by.get_full_name() or change_request.initiated_by.username),
            ('Implement By:', change_request.implement_by.get_full_name() or change_request.implement_by.username),
            ('Raised Date:', change_request.raised_date.strftime('%Y-%m-%d') if change_request.raised_date else 'N/A'),
            ('Change Type:', change_request.get_change_type_display()),
            ('Downtime Required:', change_request.get_downtime_requirements_display()),
        ]
        
        # Fill the table
        for i, (label, value) in enumerate(data):
            row = table.rows[i]
            row.cells[0].text = label
            row.cells[1].text = str(value)
            
            # Make first column bold
            row.cells[0].paragraphs[0].runs[0].font.bold = True
        
        self.doc.add_paragraph()
    
    def add_change_details(self, change_request):
        """Add change details section"""
        self.doc.add_heading('CHANGE DETAILS', level=1)
        
        # Reason for change
        self.doc.add_paragraph('Reason for Change:', style='Heading 2')
        self.doc.add_paragraph(change_request.reason_for_change or 'N/A')
        
        # Change impact table
        table = self.doc.add_table(rows=2, cols=2)
        table.style = 'Table Grid'
        
        impact_data = [
            ('Change Impact:', change_request.get_change_impact_display()),
            ('Impact Description:', change_request.change_impact_description or 'N/A'),
        ]
        
        for i, (label, value) in enumerate(impact_data):
            row = table.rows[i]
            row.cells[0].text = label
            row.cells[1].text = str(value)
            row.cells[0].paragraphs[0].runs[0].font.bold = True
        
        # Deployment details
        self.doc.add_paragraph('Deployment Details:', style='Heading 2')
        self.doc.add_paragraph(change_request.deployment_details or 'N/A')
        
        self.doc.add_paragraph()
    
    def add_risk_assessment(self, change_request):
        """Add risk assessment section"""
        self.doc.add_heading('RISK ASSESSMENT', level=1)
        
        # Risk level table
        table = self.doc.add_table(rows=1, cols=2)
        table.style = 'Table Grid'
        
        row = table.rows[0]
        row.cells[0].text = 'Risk Level:'
        row.cells[1].text = change_request.get_risk_level_display()
        row.cells[0].paragraphs[0].runs[0].font.bold = True
        
        # Rollback plan
        self.doc.add_paragraph('Rollback Plan:', style='Heading 2')
        self.doc.add_paragraph(change_request.rollback_plan or 'N/A')
        
        self.doc.add_paragraph()
    
    def add_approval_section(self, change_request):
        """Add approval section"""
        self.doc.add_heading('APPROVAL STATUS', level=1)
        
        # Overall status table
        table = self.doc.add_table(rows=3, cols=2)
        table.style = 'Table Grid'
        
        status_data = [
            ('Overall Status:', change_request.get_status_display()),
            ('Created Date:', change_request.created_at.strftime('%Y-%m-%d %H:%M')),
            ('Last Updated:', change_request.updated_at.strftime('%Y-%m-%d %H:%M')),
        ]
        
        for i, (label, value) in enumerate(status_data):
            row = table.rows[i]
            row.cells[0].text = label
            row.cells[1].text = str(value)
            row.cells[0].paragraphs[0].runs[0].font.bold = True
        
        # Approval details
        approvals = change_request.approvals.all().order_by('level')
        if approvals:
            self.doc.add_paragraph('APPROVAL DETAILS', style='Heading 2')
            
            for approval in approvals:
                # Add approval section
                approval_heading = self.doc.add_paragraph(f'{approval.get_level_display()} Approval - {approval.get_status_display()}', style='Heading 3')
                
                # Create approval details table
                approval_table = self.doc.add_table(rows=0, cols=2)
                approval_table.style = 'Table Grid'
                
                # Add approval data
                approval_data = [
                    ('Approver:', approval.approver.get_full_name() or approval.approver.username),
                    ('Status:', approval.get_status_display()),
                    ('Date:', approval.approved_at.strftime('%Y-%m-%d %H:%M') if approval.approved_at else 'Pending'),
                ]
                
                if approval.comments:
                    approval_data.append(('Comments:', approval.comments))
                
                if approval.rejection_reason:
                    approval_data.append(('Rejection Reason:', approval.rejection_reason))
                
                for label, value in approval_data:
                    row = approval_table.add_row()
                    row.cells[0].text = label
                    row.cells[1].text = str(value)
                    row.cells[0].paragraphs[0].runs[0].font.bold = True
                
                self.doc.add_paragraph()  # Add space between approvals
        
        # Footer
        self.doc.add_paragraph()
        footer_para = self.doc.add_paragraph()
        footer_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        footer_run = footer_para.add_run(
            f"Generated on: {change_request.updated_at.strftime('%Y-%m-%d %H:%M:%S')}\n"
            "This is a system-generated document."
        )
        footer_run.font.size = Pt(10)
        footer_run.italic = True
