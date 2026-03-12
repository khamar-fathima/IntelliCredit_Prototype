"""
Enhanced Credit Appraisal Memo (CAM) Generator
Generates professional Word/PDF documents with Five Cs framework,
loan recommendations, and comprehensive analysis.
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import os

try:
    from docx import Document
    from docx.shared import Inches, Pt, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


class CAMGenerator:
    """
    Credit Appraisal Memo Generator.
    Creates professional CAM documents in Word format.
    """
    
    def __init__(self):
        self.document = None
    
    def generate_cam_document(
        self,
        company_name: str,
        five_cs_result: Dict[str, Any],
        recommendation: Any,
        fin_data: Dict[str, float],
        loan_details: Dict[str, Any],
        business_profile: Dict[str, Any],
        credit_history: Dict[str, Any],
        research_data: Dict[str, Any] = None,
        officer_notes: List[Any] = None,
        officer_adjustment: int = 0
    ) -> str:
        """
        Generate comprehensive CAM document.
        
        Args:
            company_name: Company name
            five_cs_result: Five Cs assessment
            recommendation: Loan recommendation
            fin_data: Financial metrics
            loan_details: Loan details
            business_profile: Business profile
            credit_history: Credit history
            research_data: Research findings
            officer_notes: Officer notes
            officer_adjustment: Score adjustment from notes
            
        Returns:
            Path to generated document
        """
        if not DOCX_AVAILABLE:
            return "Word document generation requires python-docx library"
        
        self.document = Document()
        
        # Set document styles
        self._set_styles()
        
        # Title
        self._add_title(company_name)
        
        # Executive Summary
        self._add_executive_summary(company_name, five_cs_result, recommendation)
        
        # Five Cs Analysis
        self._add_five_cs_analysis(five_cs_result)
        
        # Financial Analysis
        self._add_financial_analysis(fin_data)
        
        # Loan Proposal
        self._add_loan_proposal(loan_details, recommendation)
        
        # Recommendation
        self._add_recommendation_section(recommendation)
        
        # Risk Assessment
        self._add_risk_assessment(five_cs_result, research_data)
        
        # Officer Notes
        if officer_notes:
            self._add_officer_notes(officer_notes, officer_adjustment)
        
        # Research Findings
        if research_data:
            self._add_research_findings(research_data)
        
        # Terms and Conditions
        self._add_terms_conditions(recommendation)
        
        # Save document
        filename = f"CAM_{company_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.docx"
        filepath = os.path.join(os.getcwd(), filename)
        self.document.save(filepath)
        
        return filepath
    
    def _set_styles(self):
        """Set document styles."""
        # Title style
        style = self.document.styles['Title']
        style.font.size = Pt(24)
        style.font.bold = True
        
        # Heading styles
        for level in [1, 2, 3]:
            style = self.document.styles[f'Heading {level}']
            style.font.size = Pt(16 - (level * 2))
            style.font.bold = True
    
    def _add_title(self, company_name: str):
        """Add document title."""
        title = self.document.add_heading('CREDIT APPRAISAL MEMO', 0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        subtitle = self.document.add_paragraph()
        subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = subtitle.add_run(f"for {company_name}")
        run.font.size = Pt(18)
        run.font.bold = True
        
        # Date
        date_para = self.document.add_paragraph()
        date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        date_para.add_run(f"Date: {datetime.now().strftime('%d %B %Y')}").font.size = Pt(11)
        
        self.document.add_paragraph("_" * 60)
    
    def _add_executive_summary(
        self, 
        company_name: str, 
        five_cs: Dict, 
        recommendation: Any
    ):
        """Add executive summary section."""
        self.document.add_heading('1. EXECUTIVE SUMMARY', 1)
        
        score = five_cs.get('overall_score', 0)
        rating = 'AAA' if score >= 80 else 'AA' if score >= 65 else 'A' if score >= 50 else 'BBB' if score >= 35 else 'BB'
        
        # Overall assessment
        p = self.document.add_paragraph()
        p.add_run(f"Company: ").bold = True
        p.add_run(company_name)
        
        p = self.document.add_paragraph()
        p.add_run(f"Credit Score: ").bold = True
        p.add_run(f"{score}/100 ({rating} Rated)")
        
        p = self.document.add_paragraph()
        p.add_run(f"Decision: ").bold = True
        if recommendation.approved:
            p.add_run("APPROVED").font.color.rgb = RGBColor(0, 128, 0)
        else:
            p.add_run("NOT APPROVED").font.color.rgb = RGBColor(255, 0, 0)
        
        p = self.document.add_paragraph()
        p.add_run(f"Recommended Loan Amount: ").bold = True
        p.add_run(f"₹{recommendation.recommended_amount:,.0f}")
        
        p = self.document.add_paragraph()
        p.add_run(f"Interest Rate: ").bold = True
        p.add_run(f"{recommendation.interest_rate:.2f}% p.a.")
        
        self.document.add_paragraph()
    
    def _add_five_cs_analysis(self, five_cs: Dict):
        """Add Five Cs analysis section."""
        self.document.add_heading('2. FIVE Cs ASSESSMENT', 1)
        
        for c_name in ['Character', 'Capacity', 'Capital', 'Collateral', 'Conditions']:
            c_key = c_name.lower()
            if c_key in five_cs:
                c_data = five_cs[c_key]
                self.document.add_heading(f"2.{['Character', 'Capacity', 'Capital', 'Collateral', 'Conditions'].index(c_name)+1} {c_name}", 2)
                
                # Score
                p = self.document.add_paragraph()
                p.add_run(f"Score: ").bold = True
                p.add_run(f"{c_data.get('score', 0)}/100 - {c_data.get('assessment', 'N/A')}")
                
                # Factors
                factors = c_data.get('factors', [])
                if factors:
                    self.document.add_paragraph("Key Factors:", style='List Bullet')
                    for factor in factors[:5]:
                        self.document.add_paragraph(factor, style='List Bullet')
                
                self.document.add_paragraph()
    
    def _add_financial_analysis(self, fin_data: Dict):
        """Add financial analysis section."""
        self.document.add_heading('3. FINANCIAL ANALYSIS', 1)
        
        # Key metrics table
        table = self.document.add_table(rows=6, cols=2)
        table.style = 'Table Grid'
        
        metrics = [
            ('Revenue', f"₹{fin_data.get('revenue', 0):,.0f}"),
            ('Net Profit', f"₹{fin_data.get('profit', 0):,.0f}"),
            ('Total Debt', f"₹{fin_data.get('debt', 0):,.0f}"),
            ('Shareholder Equity', f"₹{fin_data.get('equity', 0):,.0f}"),
            ('Debt-to-Equity Ratio', f"{fin_data.get('debt_to_equity', 0):.2f}"),
            ('Profit Margin', f"{fin_data.get('profit_margin', 0):.1f}%")
        ]
        
        for i, (metric, value) in enumerate(metrics):
            row = table.rows[i]
            row.cells[0].text = metric
            row.cells[1].text = value
        
        self.document.add_paragraph()
    
    def _add_loan_proposal(self, loan_details: Dict, recommendation: Any):
        """Add loan proposal section."""
        self.document.add_heading('4. LOAN PROPOSAL', 1)
        
        table = self.document.add_table(rows=5, cols=2)
        table.style = 'Table Grid'
        
        data = [
            ('Requested Amount', f"₹{loan_details.get('loan_amount', 0):,.0f}"),
            ('Recommended Amount', f"₹{recommendation.recommended_amount:,.0f}"),
            ('Purpose', loan_details.get('loan_purpose', 'N/A')),
            ('Tenure', f"{loan_details.get('loan_tenure', 0)} months"),
            ('Collateral', loan_details.get('collateral_type', 'N/A'))
        ]
        
        for i, (label, value) in enumerate(data):
            row = table.rows[i]
            row.cells[0].text = label
            row.cells[1].text = value
        
        self.document.add_paragraph()
    
    def _add_recommendation_section(self, recommendation: Any):
        """Add recommendation section."""
        self.document.add_heading('5. RECOMMENDATION', 1)
        
        # Decision
        p = self.document.add_paragraph()
        p.add_run("DECISION: ").bold = True
        if recommendation.approved:
            p.add_run("APPROVED").bold = True
            p.add_run(" - Application meets credit criteria")
        else:
            p.add_run("NOT APPROVED").bold = True
            p.add_run(" - Does not meet credit criteria")
        
        # Reasoning
        self.document.add_heading('Reasoning:', 2)
        for reason in recommendation.decision_reasoning[:5]:
            self.document.add_paragraph(reason, style='List Bullet')
        
        # Conditions
        if recommendation.conditions:
            self.document.add_heading('Conditions:', 2)
            for condition in recommendation.conditions:
                self.document.add_paragraph(condition, style='List Bullet')
        
        # Warnings
        if recommendation.warnings:
            self.document.add_heading('Warnings:', 2)
            for warning in recommendation.warnings:
                self.document.add_paragraph(warning, style='List Bullet')
        
        self.document.add_paragraph()
    
    def _add_risk_assessment(self, five_cs: Dict, research_data: Optional[Dict]):
        """Add risk assessment section."""
        self.document.add_heading('6. RISK ASSESSMENT', 1)
        
        # Overall risk
        score = five_cs.get('overall_score', 0)
        risk = 'LOW' if score >= 60 else 'MEDIUM' if score >= 40 else 'HIGH'
        
        p = self.document.add_paragraph()
        p.add_run(f"Overall Risk Category: ").bold = True
        p.add_run(risk)
        
        # Five Cs risk breakdown
        self.document.add_paragraph("\nRisk by Category:", style='List Bullet')
        for c_name in ['Character', 'Capacity', 'Capital', 'Collateral', 'Conditions']:
            c_key = c_name.lower()
            if c_key in five_cs:
                c_score = five_cs[c_key].get('score', 0)
                c_risk = 'LOW' if c_score >= 60 else 'MEDIUM' if c_score >= 40 else 'HIGH'
                self.document.add_paragraph(f"{c_name}: {c_risk} ({c_score}/100)", style='List Bullet')
        
        # Research risks
        if research_data and research_data.get('risk_signals'):
            self.document.add_paragraph("\nExternal Risk Signals:", style='List Bullet')
            for signal in research_data['risk_signals'][:5]:
                self.document.add_paragraph(signal, style='List Bullet')
        
        self.document.add_paragraph()
    
    def _add_officer_notes(self, notes: List, adjustment: int):
        """Add credit officer notes section."""
        self.document.add_heading('7. CREDIT OFFICER OBSERVATIONS', 1)
        
        p = self.document.add_paragraph()
        p.add_run(f"Net Score Adjustment: ").bold = True
        p.add_run(f"{adjustment:+d} points")
        
        p = self.document.add_paragraph()
        p.add_run(f"Total Notes: ").bold = True
        p.add_run(f"{len(notes)}")
        
        self.document.add_paragraph("\nDetailed Observations:")
        
        for note in notes[:5]:
            p = self.document.add_paragraph()
            p.add_run(f"• [{note.category}] {note.subject}").bold = True
            p.add_run(f"\n  {note.content}")
            p.add_run(f"\n  Impact: {note.impact} ({note.score_adjustment:+d})")
        
        self.document.add_paragraph()
    
    def _add_research_findings(self, research_data: Dict):
        """Add research findings section."""
        self.document.add_heading('8. RESEARCH FINDINGS', 1)
        
        # Litigation
        litigation = research_data.get('litigation', {})
        if litigation.get('has_litigation'):
            self.document.add_paragraph("⚠ Litigation History Found", style='List Bullet')
            p = self.document.add_paragraph()
            p.add_run(f"Total Cases: {litigation.get('total_cases', 0)}")
        else:
            self.document.add_paragraph("✓ No major litigation found", style='List Bullet')
        
        # Regulatory
        regulatory = research_data.get('regulatory', {})
        p = self.document.add_paragraph()
        p.add_run("Regulatory Status: ").bold = True
        p.add_run(regulatory.get('compliance_status', 'Unknown'))
        
        # Risk signals
        signals = research_data.get('risk_signals', [])
        if signals:
            self.document.add_paragraph("\nKey Risk Signals:")
            for signal in signals[:3]:
                self.document.add_paragraph(signal, style='List Bullet')
        
        self.document.add_paragraph()
    
    def _add_terms_conditions(self, recommendation: Any):
        """Add terms and conditions section."""
        self.document.add_heading('9. TERMS AND CONDITIONS', 1)
        
        standard_terms = [
            "Loan disbursement subject to legal verification of documents",
            "Interest rate may be subject to revision based on risk assessment",
            "Collateral security must be legally vetted",
            "Regular monitoring and periodic review required",
            "All standard terms and conditions of the bank apply"
        ]
        
        for term in standard_terms:
            self.document.add_paragraph(term, style='List Number')
        
        # Signatures
        self.document.add_paragraph("\n" + "_" * 60)
        self.document.add_paragraph("\nPrepared By: ______________________")
        self.document.add_paragraph("\nVerified By: ______________________")
        self.document.add_paragraph("\nApproved By: ______________________")


def generate_cam(
    company_name: str,
    five_cs_result: Dict,
    recommendation: Any,
    **kwargs
) -> str:
    """Convenience function to generate CAM."""
    generator = CAMGenerator()
    return generator.generate_cam_document(
        company_name,
        five_cs_result,
        recommendation,
        **kwargs
    )

