"""
GST Validation Module for Indian Corporate Lending
Handles GSTR-2A vs GSTR-3B reconciliation and GST compliance analysis.
This is critical for detecting potential fraud in Indian GST returns.
"""

import re
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class GSTValidationResult:
    """Result of GST validation analysis."""
    is_valid: bool
    risk_score: int  # 0-100
    discrepancies: List[str]
    warnings: List[str]
    summary: str
    gstr2a_vs_gstr3b: Dict[str, float]  # Comparison metrics
    tax_credit_analysis: Dict[str, Any]
    recommendation: str


class GSTValidator:
    """
    Validates GST returns and detects potential fraud.
    GSTR-2A is the auto-drafted input tax credit from supplier returns
    GSTR-3B is the monthly return filed by the taxpayer
    """
    
    # Thresholds for validation (Indian context)
    DISCREPANCY_THRESHOLDS = {
        'input_tax_credit': 0.10,  # 10% variance
        'sales': 0.05,              # 5% variance
        'tax_liability': 0.08       # 8% variance
    }
    
    # Red flag indicators
    RED_FLAGS = [
        'high_credit_claim_without_turnover',
        'consistent_input_tax_exceeds_output',
        'sudden_gst_filer_becomes_inactive',
        'mismatch_in_gstr1_vs_gstr3b',
        'circular_trading_pattern'
    ]
    
    def __init__(self):
        self.validation_result: Optional[GSTValidationResult] = None
    
    def validate_gst_returns(
        self,
        gstr3b_data: Dict[str, Any],
        gstr2a_data: Optional[Dict[str, Any]] = None,
        bank_statement: Optional[Dict[str, Any]] = None,
        gstr1_data: Optional[Dict[str, Any]] = None
    ) -> GSTValidationResult:
        """
        Comprehensive GST validation.
        
        Args:
            gstr3b_data: GSTR-3B return data (sales, tax liability, ITC claimed)
            gstr2a_data: GSTR-2A data (ITC available from suppliers)
            bank_statement: Bank statement for cross-validation
            gstr1_data: GSTR-1 data (sales reported to GSTN)
            
        Returns:
            GSTValidationResult with validation findings
        """
        discrepancies = []
        warnings = []
        risk_score = 0
        
        # Extract GSTR-3B metrics
        gstr3b_itc_claimed = gstr3b_data.get('input_tax_credit_claimed', 0)
        gstr3b_tax_liability = gstr3b_data.get('tax_liability', 0)
        gstr3b_sales = gstr3b_data.get('total_supplies', 0)
        gstr3b_period = gstr3b_data.get('period', 'Unknown')
        
        # Extract GSTR-2A metrics
        gstr2a_itc_available = gstr2a_data.get('itc_available', 0) if gstr2a_data else gstr3b_itc_claimed
        
        # Extract GSTR-1 metrics
        gstr1_sales = gstr1_data.get('total_supplies', 0) if gstr1_data else gstr3b_sales
        
        # === GSTR-2A vs GSTR-3B Comparison ===
        gstr_comparison = self._compare_gstr2a_gstr3b(
            gstr3b_itc_claimed, gstr2a_itc_available
        )
        
        if gstr_comparison['discrepancy']:
            discrepancies.append(
                f"GSTR-2A ITC (₹{gstr2a_itc_available:,.0f}) vs GSTR-3B ITC Claimed (₹{gstr3b_itc_claimed:,.0f}): "
                f"{gstr_comparison['variance_percent']:.1f}% variance"
            )
            risk_score += gstr_comparison['risk_addition']
        
        # === GSTR-1 vs GSTR-3B Comparison ===
        if gstr1_data and gstr1_sales > 0:
            sales_variance = abs(gstr1_sales - gstr3b_sales) / gstr3b_sales if gstr3b_sales > 0 else 0
            if sales_variance > self.DISCREPANCY_THRESHOLDS['sales']:
                discrepancies.append(
                    f"GSTR-1 Sales (₹{gstr1_sales:,.0f}) vs GSTR-3B (₹{gstr3b_sales:,.0f}): "
                    f"{sales_variance*100:.1f}% variance"
                )
                risk_score += 20
        
        # === ITC Claim Analysis ===
        itc_analysis = self._analyze_input_tax_credit(
            gstr3b_itc_claimed, gstr3b_tax_liability, gstr3b_sales
        )
        
        if itc_analysis['red_flags']:
            for flag in itc_analysis['red_flags']:
                warnings.append(flag)
                risk_score += 15
        
        # === Bank Statement Cross-Validation ===
        if bank_statement:
            bank_validation = self._cross_validate_with_bank(
                bank_statement, gstr3b_sales, gstr3b_tax_liability
            )
            if bank_validation['flags']:
                for flag in bank_validation['flags']:
                    warnings.append(flag)
                    risk_score += bank_validation['risk_addition']
        
        # === Generate Summary ===
        risk_score = min(100, risk_score)
        
        if risk_score < 20:
            summary = "GST compliance appears satisfactory with minimal discrepancies"
            recommendation = "Proceed with standard due diligence"
            is_valid = True
        elif risk_score < 50:
            summary = "Some GST discrepancies detected - requires clarification"
            recommendation = "Request additional documentation and clarification"
            is_valid = True
        else:
            summary = "Significant GST discrepancies detected - HIGH RISK"
            recommendation = "Enhanced due diligence required - verify with GST portal"
            is_valid = False
        
        self.validation_result = GSTValidationResult(
            is_valid=is_valid,
            risk_score=risk_score,
            discrepancies=discrepancies,
            warnings=warnings,
            summary=summary,
            gstr2a_vs_gstr3b=gstr_comparison,
            tax_credit_analysis=itc_analysis,
            recommendation=recommendation
        )
        
        return self.validation_result
    
    def _compare_gstr2a_gstr3b(
        self,
        gstr3b_itc: float,
        gstr2a_itc: float
    ) -> Dict[str, Any]:
        """Compare ITC claimed in GSTR-3B vs available in GSTR-2A."""
        
        if gstr2a_itc == 0:
            return {
                'discrepancy': gstr3b_itc > 0,
                'variance_percent': 100.0 if gstr3b_itc > 0 else 0,
                'risk_addition': 30 if gstr3b_itc > 0 else 0,
                'gstr3b_itc': gstr3b_itc,
                'gstr2a_itc': gstr2a_itc
            }
        
        # Calculate variance
        variance = (gstr3b_itc - gstr2a_itc) / gstr2a_itc
        variance_percent = abs(variance) * 100
        
        # Determine if discrepancy exceeds threshold
        threshold = self.DISCREPANCY_THRESHOLDS['input_tax_credit'] * 100
        
        is_discrepancy = variance_percent > threshold
        risk_addition = min(40, int(variance_percent))
        
        # Check for reverse charge anomalies
        if gstr3b_itc > gstr2a_itc * 1.2:  # Claiming 20% more than available
            is_discrepancy = True
            risk_addition = max(risk_addition, 25)
        
        return {
            'discrepancy': is_discrepancy,
            'variance_percent': variance_percent,
            'risk_addition': risk_addition,
            'gstr3b_itc': gstr3b_itc,
            'gstr2a_itc': gstr2a_itc,
            'explanation': 'GSTR-3B ITC should not exceed GSTR-2A ITC available'
        }
    
    def _analyze_input_tax_credit(
        self,
        itc_claimed: float,
        tax_liability: float,
        sales: float
    ) -> Dict[str, Any]:
        """Analyze input tax credit patterns for red flags."""
        
        red_flags = []
        
        # Calculate ITC to sales ratio
        if sales > 0:
            itc_to_sales = (itc_claimed / sales) * 100
        else:
            itc_to_sales = 0
        
        # Normal ITC to sales ratio should be around 10-15% for manufacturing
        if itc_to_sales > 25:
            red_flags.append(
                f"Abnormally high ITC claimed ({itc_to_sales:.1f}% of sales) - verify input purchases"
            )
        
        # Check if ITC exceeds output tax liability
        if tax_liability > 0 and itc_claimed > tax_liability * 1.5:
            red_flags.append(
                f"ITC claimed (₹{itc_claimed:,.0f}) significantly exceeds output tax (₹{tax_liability:,.0f})"
            )
        
        # Check for zero sales with high ITC
        if sales == 0 and itc_claimed > 0:
            red_flags.append("High ITC claimed despite zero/low sales - potential fraud indicator")
        
        return {
            'itc_to_sales_ratio': itc_to_sales,
            'itc_claimed': itc_claimed,
            'tax_liability': tax_liability,
            'red_flags': red_flags,
            'assessment': 'HIGH RISK' if red_flags else 'NORMAL'
        }
    
    def _cross_validate_with_bank(
        self,
        bank_statement: Dict[str, Any],
        gstr_sales: float,
        gst_tax_liability: float
    ) -> Dict[str, Any]:
        """Cross-validate GST data with bank statement."""
        
        flags = []
        risk_addition = 0
        
        total_credits = bank_statement.get('total_credits', 0)
        cash_deposits = bank_statement.get('cash_deposits', 0)
        
        # Check: Bank credits should generally align with reported sales (with adjustments)
        # Sales reported in GST is ex-tax, bank credits include tax collected
        
        if total_credits > 0 and gstr_sales > 0:
            # Add GST component to sales (assume 18% average)
            gstr_sales_with_tax = gstr_sales * 1.18
            
            ratio = total_credits / gstr_sales_with_tax
            
            if ratio > 1.5:
                flags.append(
                    f"Bank credits ({ratio:.1f}x) significantly exceed GST sales - possible circular trading"
                )
                risk_addition = 30
            elif ratio > 1.2:
                flags.append(
                    "Bank credits moderately exceed GST sales - verify business nature"
                )
                risk_addition = 15
        
        # Cash deposit analysis
        if cash_deposits > 0 and gstr_sales > 0:
            cash_ratio = cash_deposits / gstr_sales
            
            if cash_ratio < 0.02:  # Less than 2%
                flags.append(
                    "Very low cash deposits relative to GST sales - verify cash handling"
                )
                risk_addition += 10
            elif cash_ratio > 0.5:  # More than 50%
                flags.append(
                    "High cash deposits relative to sales - verify cash transactions"
                )
                risk_addition += 15
        
        return {
            'flags': flags,
            'risk_addition': risk_addition,
            'bank_to_sales_ratio': ratio if total_credits > 0 and gstr_sales > 0 else 0
        }
    
    def generate_gst_report(self) -> str:
        """Generate a formatted GST validation report."""
        if not self.validation_result:
            return "No validation performed yet."
        
        result = self.validation_result
        lines = []
        
        lines.append("=" * 70)
        lines.append("GST VALIDATION REPORT")
        lines.append("=" * 70)
        lines.append("")
        
        lines.append(f"Period: {result.gstr2a_vs_gstr3b.get('period', 'N/A')}")
        lines.append(f"Validation Date: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        lines.append("")
        
        lines.append("-" * 70)
        lines.append("RISK ASSESSMENT")
        lines.append("-" * 70)
        lines.append(f"Risk Score: {result.risk_score}/100")
        lines.append(f"Status: {'VALID' if result.is_valid else 'VALIDATION FAILED'}")
        lines.append(f"Recommendation: {result.recommendation}")
        lines.append("")
        
        lines.append("-" * 70)
        lines.append("GSTR-2A vs GSTR-3B COMPARISON")
        lines.append("-" * 70)
        comp = result.gstr2a_vs_gstr3b
        lines.append(f"GSTR-3B ITC Claimed: ₹{comp.get('gstr3b_itc', 0):,.0f}")
        lines.append(f"GSTR-2A ITC Available: ₹{comp.get('gstr2a_itc', 0):,.0f}")
        lines.append(f"Variance: {comp.get('variance_percent', 0):.1f}%")
        lines.append("")
        
        if result.discrepancies:
            lines.append("-" * 70)
            lines.append("DISCREPANCIES")
            lines.append("-" * 70)
            for d in result.discrepancies:
                lines.append(f"⚠ {d}")
            lines.append("")
        
        if result.warnings:
            lines.append("-" * 70)
            lines.append("WARNINGS")
            lines.append("-" * 70)
            for w in result.warnings:
                lines.append(f"⚠ {w}")
            lines.append("")
        
        if result.tax_credit_analysis.get('red_flags'):
            lines.append("-" * 70)
            lines.append("RED FLAGS")
            lines.append("-" * 70)
            for flag in result.tax_credit_analysis['red_flags']:
                lines.append(f"🚨 {flag}")
            lines.append("")
        
        lines.append("-" * 70)
        lines.append("SUMMARY")
        lines.append("-" * 70)
        lines.append(result.summary)
        
        return "\n".join(lines)


def validate_gst_returns(**kwargs) -> GSTValidationResult:
    """Convenience function for GST validation."""
    validator = GSTValidator()
    return validator.validate_gst_returns(**kwargs)


# Sample data for testing
SAMPLE_GSTR3B = {
    'period': 'FY2023-24 Q3',
    'total_supplies': 50000000,  # ₹5 Crore
    'tax_liability': 9000000,      # ₹9 Lakh
    'input_tax_credit_claimed': 7000000,  # ₹7 Lakh
    'cash_supplies': 10000000,
    'e_commerce_supplies': 5000000
}

SAMPLE_GSTR2A = {
    'period': 'FY2023-24 Q3',
    'itc_available': 6500000,  # ₹6.5 Lakh (less than claimed)
    'itc_from_reverse_charge': 500000
}

SAMPLE_BANK = {
    'total_credits': 55000000,
    'cash_deposits': 800000,
    'utr_transfers': 42000000,
    'cheque_deposits': 12000000
}

