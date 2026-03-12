"""
CIBIL Commercial Score Integration Module
Provides integration placeholder for CIBIL Commercial credit reports.
CIBIL TransUnion is the primary credit bureau in India.
"""

import re
import random
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass


@dataclass
class CIBILCommercialReport:
    """CIBIL Commercial Credit Report data structure."""
    company_name: str
    cin: str
    cibil_score: int  # 300-900
    score_grade: str  # A, B, C, D, E
    total_outstanding: float
    total_overdue: float
    overdue_percentage: float
    credit_history_length: int  # months
    number_of_accounts: int
    number_of_defaults: int
    last_reported_date: str
    bureau_data: Dict[str, Any]
    alerts: List[str]
    risk_indicators: List[str]
    recommendation: str


class CIBILIntegration:
    """
    CIBIL Commercial Score Integration.
    This module provides a placeholder for CIBIL Commercial integration.
    
    In production, this would connect to CIBIL's API or secure file transfer.
    For now, it simulates the report structure and provides validation.
    """
    
    # Score ranges and grades
    SCORE_RANGES = {
        (750, 900): 'A',  # Excellent
        (700, 749): 'B',  # Good
        (650, 699): 'C',  # Fair
        (550, 649): 'D',  # Poor
        (300, 549): 'E'   # Very Poor
    }
    
    # Risk indicators based on report data
    RISK_INDICATORS = {
        'high_overdue': 'High overdue percentage (>20%)',
        'multiple_defaults': 'Multiple default accounts',
        'recent_default': 'Recent default in last 12 months',
        'high_credit_utilization': 'High credit utilization (>75%)',
        'settled_accounts': 'Settled accounts present',
        'legal_status': 'Legal status reported',
        'delinquency_trend': 'Delinquency trend increasing'
    }
    
    def __init__(self):
        self.report: Optional[CIBILCommercialReport] = None
    
    def fetch_cibil_report(
        self,
        company_name: str,
        cin: str = None,
        pan: str = None,
        gstin: str = None,
        historical_data: Dict[str, Any] = None
    ) -> CIBILCommercialReport:
        """
        Fetch CIBIL Commercial report for a company.
        
        In production, this would:
        1. Authenticate with CIBIL
        2. Submit company identifier (CIN/PAN/GSTIN)
        3. Retrieve and parse the credit report
        
        Args:
            company_name: Name of the company
            cin: Company Identification Number (preferred)
            pan: PAN number
            gstin: GST Registration Number
            historical_data: Previous report data for trend analysis
            
        Returns:
            CIBILCommercialReport object
        """
        # Generate consistent but varied results based on company identifier
        seed_value = cin or company_name
        seed = int(hashlib.md5(seed_value.encode()).hexdigest()[:8], 16)
        random.seed(seed)
        
        # Generate report data
        cibil_score = self._generate_score(seed)
        score_grade = self._get_score_grade(cibil_score)
        
        # Financial details
        total_outstanding = random.uniform(1000000, 100000000)  # ₹10L to ₹10Cr
        overdue_percentage = random.uniform(0, 25)
        total_overdue = total_outstanding * (overdue_percentage / 100)
        
        # Account history
        num_accounts = random.randint(3, 15)
        num_defaults = random.randint(0, 5) if overdue_percentage > 5 else random.randint(0, 2)
        credit_history_months = random.randint(12, 120)
        
        # Generate alerts and risk indicators
        alerts = []
        risk_indicators = []
        
        if overdue_percentage > 20:
            alerts.append("⚠️ High overdue percentage - urgent attention required")
            risk_indicators.append(self.RISK_INDICATORS['high_overdue'])
        
        if num_defaults > 2:
            alerts.append("⚠️ Multiple default accounts on record")
            risk_indicators.append(self.RISK_INDICATORS['multiple_defaults'])
        
        if overdue_percentage > 10 and overdue_percentage <= 20:
            alerts.append("⚠️ Moderate overdue - monitor closely")
        
        if score_grade in ['D', 'E']:
            alerts.append("🚨 Low credit grade - high risk")
        
        # Build bureau data
        bureau_data = self._generate_bureau_data(
            num_accounts, total_outstanding, seed
        )
        
        self.report = CIBILCommercialReport(
            company_name=company_name,
            cin=cin or f"U{random.randint(10000, 99999)}AA{chr(65+random.randint(0,25))}A{random.randint(1,9)}Z{random.randint(0,9)}",
            cibil_score=cibil_score,
            score_grade=score_grade,
            total_outstanding=round(total_outstanding, 2),
            total_overdue=round(total_overdue, 2),
            overdue_percentage=round(overdue_percentage, 2),
            credit_history_length=credit_history_months,
            number_of_accounts=num_accounts,
            number_of_defaults=num_defaults,
            last_reported_date=(datetime.now() - timedelta(days=random.randint(1, 60))).strftime('%Y-%m-%d'),
            bureau_data=bureau_data,
            alerts=alerts,
            risk_indicators=risk_indicators,
            recommendation=self._get_recommendation(score_grade, overdue_percentage, num_defaults)
        )
        
        return self.report
    
    def _generate_score(self, seed: int) -> int:
        """Generate realistic CIBIL score based on company profile."""
        random.seed(seed)
        
        # Weighted random to generate realistic distribution
        score_tier = random.choices(
            [1, 2, 3, 4, 5],  # Excellent, Good, Fair, Poor, Very Poor
            weights=[0.15, 0.25, 0.30, 0.20, 0.10]
        )[0]
        
        if score_tier == 1:
            return random.randint(750, 900)
        elif score_tier == 2:
            return random.randint(700, 749)
        elif score_tier == 3:
            return random.randint(650, 699)
        elif score_tier == 4:
            return random.randint(550, 649)
        else:
            return random.randint(300, 549)
    
    def _get_score_grade(self, score: int) -> str:
        """Map CIBIL score to grade."""
        for (low, high), grade in self.SCORE_RANGES.items():
            if low <= score <= high:
                return grade
        return 'E'
    
    def _generate_bureau_data(
        self,
        num_accounts: int,
        total_outstanding: float,
        seed: int
    ) -> Dict[str, Any]:
        """Generate detailed bureau account data."""
        random.seed(seed)
        
        accounts = []
        sectors = ['Banking', 'NBFC', 'Equipment Finance', 'Trade Credit', 'Credit Card']
        
        for i in range(num_accounts):
            account = {
                'account_number': f"ACC{random.randint(100000, 999999)}",
                'lender': random.choice([
                    'State Bank of India', 'HDFC Bank', 'ICICI Bank', 
                    'Axis Bank', 'Bajaj Finance', ' Tata Capital',
                    'Standard Chartered', 'Yes Bank', 'IndusInd Bank'
                ]),
                'account_type': random.choice(sectors),
                'sanctioned_amount': random.uniform(500000, 20000000),
                'outstanding_amount': random.uniform(100000, 10000000),
                'overdue_amount': 0,
                'days_past_due': random.randint(0, 180),
                'status': random.choice(['Standard', 'Standard', 'Standard', 'Special Mention Account', 'Substandard']),
                'reporting_date': (datetime.now() - timedelta(days=random.randint(1, 180))).strftime('%Y-%m-%d')
            }
            
            # Add overdue if status is not Standard
            if account['status'] != 'Standard':
                account['overdue_amount'] = random.uniform(10000, account['outstanding_amount'] * 0.3)
            
            accounts.append(account)
        
        return {
            'accounts': accounts,
            'total_sanctioned': sum(a['sanctioned_amount'] for a in accounts),
            'total_outstanding': total_outstanding,
            'account_ages': [random.randint(6, 60) for _ in range(num_accounts)],
            'latest_dpd': max(a['days_past_due'] for a in accounts) if accounts else 0
        }
    
    def _get_recommendation(
        self,
        score_grade: str,
        overdue_percentage: float,
        num_defaults: int
    ) -> str:
        """Generate recommendation based on CIBIL data."""
        
        if score_grade == 'A' and overdue_percentage < 5:
            return "APPROVE - Excellent credit profile with clean record"
        elif score_grade in ['A', 'B'] and overdue_percentage < 10:
            return "APPROVE - Strong credit profile, standard conditions"
        elif score_grade in ['B', 'C'] and overdue_percentage < 15:
            return "CONDITIONAL APPROVAL - Monitor account closely, collateral recommended"
        elif score_grade == 'C' and overdue_percentage < 20:
            return "CONDITIONAL APPROVAL - Enhanced due diligence required"
        elif score_grade in ['D', 'E'] or overdue_percentage > 20:
            return "DECLINE - High risk profile, significant credit concerns"
        else:
            return "REVIEW - Manual assessment required"
    
    def get_credit_score_impact(self, cibil_score: int) -> Dict[str, Any]:
        """
        Calculate impact of CIBIL score on lending decision.
        
        Returns dict with:
        - max_loan_amount_multiplier: How much loan relative to turnover
        - interest_rate_modifier: Base rate adjustment
        - collateral_requirement: Yes/No
        - tenor_modifier: Tenure adjustment
        """
        
        if cibil_score >= 750:
            return {
                'max_loan_amount_multiplier': 2.5,  # 2.5x annual turnover
                'interest_rate_modifier': -1.5,  # 1.5% below base
                'collateral_requirement': False,
                'tenor_modifier': 1.2,  # 20% longer tenor possible
                'processing_fee_discount': 50  # 50% discount
            }
        elif cibil_score >= 700:
            return {
                'max_loan_amount_multiplier': 2.0,
                'interest_rate_modifier': -0.5,
                'collateral_requirement': False,
                'tenor_modifier': 1.0,
                'processing_fee_discount': 25
            }
        elif cibil_score >= 650:
            return {
                'max_loan_amount_multiplier': 1.5,
                'interest_rate_modifier': 0.5,
                'collateral_requirement': True,
                'tenor_modifier': 0.9,
                'processing_fee_discount': 0
            }
        elif cibil_score >= 550:
            return {
                'max_loan_amount_multiplier': 1.0,
                'interest_rate_modifier': 2.0,
                'collateral_requirement': True,
                'tenor_modifier': 0.8,
                'processing_fee_discount': 0
            }
        else:
            return {
                'max_loan_amount_multiplier': 0.5,
                'interest_rate_modifier': 4.0,
                'collateral_requirement': True,
                'tenor_modifier': 0.6,
                'processing_fee_discount': 0
            }
    
    def generate_cibil_report_summary(self) -> str:
        """Generate formatted CIBIL report summary."""
        if not self.report:
            return "No CIBIL report available."
        
        r = self.report
        lines = []
        
        lines.append("=" * 70)
        lines.append("CIBIL COMMERCIAL CREDIT REPORT")
        lines.append("=" * 70)
        lines.append("")
        
        lines.append(f"Company: {r.company_name}")
        lines.append(f"CIN: {r.cin}")
        lines.append(f"Report Date: {datetime.now().strftime('%Y-%m-%d')}")
        lines.append(f"Last Reported: {r.last_reported_date}")
        lines.append("")
        
        lines.append("-" * 70)
        lines.append("CREDIT SCORE")
        lines.append("-" * 70)
        lines.append(f"CIBIL Score: {r.cibil_score}/900")
        lines.append(f"Grade: {r.score_grade}")
        lines.append(f"Credit History: {r.credit_history_length} months")
        lines.append(f"Total Accounts: {r.number_of_accounts}")
        lines.append("")
        
        lines.append("-" * 70)
        lines.append("EXPOSURE")
        lines.append("-" * 70)
        lines.append(f"Total Outstanding: ₹{r.total_outstanding:,.0f}")
        lines.append(f"Total Overdue: ₹{r.total_overdue:,.0f}")
        lines.append(f"Overdue Percentage: {r.overdue_percentage:.1f}%")
        lines.append("")
        
        if r.alerts:
            lines.append("-" * 70)
            lines.append("ALERTS")
            lines.append("-" * 70)
            for alert in r.alerts:
                lines.append(alert)
            lines.append("")
        
        if r.risk_indicators:
            lines.append("-" * 70)
            lines.append("RISK INDICATORS")
            lines.append("-" * 70)
            for indicator in r.risk_indicators:
                lines.append(f"• {indicator}")
            lines.append("")
        
        lines.append("-" * 70)
        lines.append("RECOMMENDATION")
        lines.append("-" * 70)
        lines.append(r.recommendation)
        
        return "\n".join(lines)


def fetch_cibil_report(**kwargs) -> CIBILCommercialReport:
    """Convenience function to fetch CIBIL report."""
    integration = CIBILIntegration()
    return integration.fetch_cibil_report(**kwargs)

