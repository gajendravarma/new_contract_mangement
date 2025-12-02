from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from io import BytesIO
import os
from django.conf import settings

class ChangeRequestPDFGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.darkblue
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceAfter=12,
            spaceBefore=12,
            textColor=colors.darkblue,
            backColor=colors.lightgrey
        ))
        
        self.styles.add(ParagraphStyle(
            name='FieldLabel',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.black,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='FieldValue',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.black
        ))
    
    def generate_pdf(self, change_request):
        """Generate PDF for change request"""
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=72, leftMargin=72, topMargin=72, bottomMargin=18)
        
        # Container for the 'Flowable' objects
        elements = []
        
        # Add logo if exists
        self.add_logo(elements)
        
        # Add title
        title = Paragraph("CHANGE MANAGEMENT FORM", self.styles['CustomTitle'])
        elements.append(title)
        elements.append(Spacer(1, 20))
        
        # Add change request details
        self.add_basic_info(elements, change_request)
        self.add_change_details(elements, change_request)
        self.add_risk_assessment(elements, change_request)
        self.add_approval_section(elements, change_request)
        
        # Build PDF
        doc.build(elements)
        
        # Get the value of the BytesIO buffer and return it
        pdf = buffer.getvalue()
        buffer.close()
        return pdf
    
    def add_logo(self, elements):
        """Add Wepsol logo to the document"""
        try:
            # Try to find logo in static files
            logo_path = os.path.join(settings.BASE_DIR, 'static', 'images', 'wepsol-logo.png')
            if not os.path.exists(logo_path):
                # Create a simple text header instead
                header = Paragraph("WEPSOL TECHNOLOGIES", self.styles['CustomTitle'])
                elements.append(header)
                elements.append(Spacer(1, 12))
                return
            
            logo = Image(logo_path, width=2*inch, height=1*inch)
            logo.hAlign = 'CENTER'
            elements.append(logo)
            elements.append(Spacer(1, 12))
        except Exception as e:
            # Fallback to text header
            header = Paragraph("WEPSOL TECHNOLOGIES", self.styles['CustomTitle'])
            elements.append(header)
            elements.append(Spacer(1, 12))
    
    def add_basic_info(self, elements, change_request):
        """Add basic information section"""
        elements.append(Paragraph("BASIC INFORMATION", self.styles['SectionHeader']))
        
        data = [
            ['Reference Number:', change_request.reference_number],
            ['Application/System:', change_request.application_system],
            ['Site:', change_request.get_site_display()],
            ['Current Access Level:', change_request.current_access_level or 'N/A'],
            ['Requested Access Level:', change_request.requested_access_level],
            ['Initiated By:', change_request.initiated_by.get_full_name() or change_request.initiated_by.username],
            ['Implement By:', change_request.implement_by.get_full_name() or change_request.implement_by.username],
            ['Raised Date:', change_request.raised_date.strftime('%Y-%m-%d') if change_request.raised_date else 'N/A'],
            ['Change Type:', change_request.get_change_type_display()],
            ['Downtime Required:', change_request.get_downtime_requirements_display()],
        ]
        
        table = Table(data, colWidths=[2.5*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 20))
    
    def add_change_details(self, elements, change_request):
        """Add change details section"""
        elements.append(Paragraph("CHANGE DETAILS", self.styles['SectionHeader']))
        
        # Reason for change
        elements.append(Paragraph("Reason for Change:", self.styles['FieldLabel']))
        elements.append(Paragraph(change_request.reason_for_change, self.styles['FieldValue']))
        elements.append(Spacer(1, 10))
        
        # Change impact
        data = [
            ['Change Impact:', change_request.get_change_impact_display()],
            ['Impact Description:', change_request.change_impact_description or 'N/A'],
        ]
        
        table = Table(data, colWidths=[2.5*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 10))
        
        # Deployment details
        elements.append(Paragraph("Deployment Details:", self.styles['FieldLabel']))
        elements.append(Paragraph(change_request.deployment_details or 'N/A', self.styles['FieldValue']))
        elements.append(Spacer(1, 20))
    
    def add_risk_assessment(self, elements, change_request):
        """Add risk assessment section"""
        elements.append(Paragraph("RISK ASSESSMENT", self.styles['SectionHeader']))
        
        data = [
            ['Risk Level:', change_request.get_risk_level_display()],
        ]
        
        table = Table(data, colWidths=[2.5*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 10))
        
        # Rollback plan
        elements.append(Paragraph("Rollback Plan:", self.styles['FieldLabel']))
        elements.append(Paragraph(change_request.rollback_plan or 'N/A', self.styles['FieldValue']))
        elements.append(Spacer(1, 20))
    
    def add_approval_section(self, elements, change_request):
        """Add approval section"""
        elements.append(Paragraph("APPROVAL STATUS", self.styles['SectionHeader']))
        
        # Overall status
        status_color = colors.green if change_request.status == 'approved' else colors.red if change_request.status == 'rejected' else colors.orange
        
        data = [
            ['Overall Status:', change_request.get_status_display()],
            ['Created Date:', change_request.created_at.strftime('%Y-%m-%d %H:%M')],
            ['Last Updated:', change_request.updated_at.strftime('%Y-%m-%d %H:%M')],
        ]
        
        table = Table(data, colWidths=[2.5*inch, 4*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 15))
        
        # Approval details
        approvals = change_request.approvals.all().order_by('level')
        if approvals:
            elements.append(Paragraph("APPROVAL DETAILS", self.styles['FieldLabel']))
            elements.append(Spacer(1, 10))
            
            for approval in approvals:
                # Create individual approval section
                approval_title = f"{approval.get_level_display()} Approval - {approval.get_status_display()}"
                elements.append(Paragraph(approval_title, self.styles['FieldLabel']))
                
                approval_data = [
                    ['Approver:', approval.approver.get_full_name() or approval.approver.username],
                    ['Status:', approval.get_status_display()],
                    ['Date:', approval.approved_at.strftime('%Y-%m-%d %H:%M') if approval.approved_at else 'Pending'],
                ]
                
                if approval.comments:
                    approval_data.append(['Comments:', approval.comments])
                
                if approval.rejection_reason:
                    approval_data.append(['Rejection Reason:', approval.rejection_reason])
                
                approval_table = Table(approval_data, colWidths=[2*inch, 4.5*inch])
                approval_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
                    ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                    ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 10),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ]))
                
                elements.append(approval_table)
                elements.append(Spacer(1, 15))
        
        elements.append(Spacer(1, 30))
        
        # Footer
        footer = Paragraph(
            f"Generated on: {change_request.updated_at.strftime('%Y-%m-%d %H:%M:%S')}<br/>"
            "This is a system-generated document.",
            self.styles['Normal']
        )
        footer.alignment = TA_CENTER
        elements.append(footer)
