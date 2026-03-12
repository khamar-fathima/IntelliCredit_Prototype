"""
Recommendation Engine Module
Provides loan amount limits, interest rate recommendations,
and explainable decision logic for credit decisions.
"""

from typing import Dict, Any, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class LoanRecommendation:
    """Complete loan recommendation."""
    approved: bool
    recommended_amount: float
    maximum_amount: float
    interest_rate: float
    tenure_months: int
    risk_premium: float
    decision_reasoning: List[str]
    conditions: List[str]
    warnings: List[str]


class RecommendationEngine:
    """
    Credit Decision Recommendation Engine.
    Suggests loan amounts, interest rates, and conditions.
    """
    
    # Base interest rates by category (Indian context)
    BASE_RATES = {
        'AAA': 8.50,   # Highest credit quality
        'AA': 9.50,
        'A': 10.50,
    }
    
    # Risk premium add-ons
    RISK_PREMIUMS = {
        'low': 0.0,
        'medium': 1.5,
        'high': 3.0,
        'very_high': 5.0
    }
    
    # Industry risk factors
    INDUSTRY_RISK = {
        'manufacturing': {'premium': 0.0, 'max_ltv': 0.75},
        'it_services': {'premium': 0.0, 'max_ltv': 0.70},
        'healthcare': {'premium': 0.0, 'max_ltv': 0.70},
        'retail': {'premium': 0.5, 'max_ltv': 0.65},
        'real_estate': {'premium': 1.0, 'max_ltv': 0.60},
        'construction': {'premium': 1.5, 'max_ltv': 0.55},
        'nbfc': {'premium': 1.0, 'max_ltv': 0.65},
        'transportation': {'premium': 1.0, 'max_ltv': 0.60}
    }
    
    def __init__(self):
        self.recommendation = None
    
    def generate_recommendation(
        self,
        company_name: str,
        five_cs_result: Dict[str, Any],
        fin_data: Dict[str, float],
        loan_details: Dict[str, Any],
        fraud_score: int,
        research_data: Dict[str, Any] = None,
        officer_adjustment: int = 0
    ) -> LoanRecommendation:
        """
        Generate comprehensive loan recommendation.
        
        Args:
            company_name: Company name
            five_cs_result: Five Cs assessment results
            fin_data: Financial metrics
            loan_details: Requested loan details
            fraud_score: Fraud risk score
            research_data: Research findings
            officer_adjustment: Score adjustment from officer notes
            
        Returns:
            Complete loan recommendation
        """
        
        # Calculate base score from Five Cs
        base_score = five_cs_result.get('overall_score', 50)
        
        # Apply officer adjustment
        adjusted_score = base_score + officer_adjustment
        
        # Determine credit rating
        credit_rating = self._get_credit_rating(adjusted_score)
        
        # Get base interest rate
        base_rate = self.BASE_RATES.get(credit_rating, 10.50)
        
        # Calculate risk premium
        risk_level = self._get_risk_level(adjusted_score, fraud_score)
        risk_premium = self.RISK_PREMIUMS.get(risk_level, 2.0)
        
        # Industry premium
        industry = loan_details.get('industry', '').lower() if loan_details.get('industry') else ''
        industry_info = self.INDUSTRY_RISK.get(industry, {'premium': 0.5, 'max_ltv': 0.65})
        
        # Calculate final interest rate
        final_rate = base_rate + risk_premium + industry_info['premium']
        
        # Calculate recommended and maximum loan amounts
        requested_amount = loan_details.get('loan_amount', 0)
        revenue = fin_data.get('revenue', 1)
        equity = fin_data.get('equity', 1)
        collateral_value = loan_details.get('collateral_value', 0)
        
        # Maximum based on financials (DSCR-based)
        max_by_revenue = revenue * industry_info['max_ltv']
        max_by_equity = equity * 2.0  # 2x equity
        max_by_collateral = collateral_value * 1.5 if collateral_value > 0 else float('inf')
        
        max_amount = min(max_by_revenue, max_by_equity, max_by_collateral)
        
        # Recommended amount (conservative - 70% of max)
        recommended_amount = max_amount * 0.7
        
        # Ensure it's not more than requested
        if recommended_amount > requested_amount:
            recommended_amount = requested_amount
        
        # Determine approval
        approved = self._should_approve(adjusted_score, fraud_score, research_data)
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            company_name, adjusted_score, credit_rating, 
            recommended_amount, final_rate, fraud_score, 
            five_cs_result, research_data
        )
        
        # Generate conditions
        conditions = self._generate_conditions(
            approved, loan_details, collateral_value, 
            recommended_amount, final_rate
        )
        
        # Generate warnings
        warnings = self._generate_warnings(
            five_cs_result, fraud_score, research_data
        )
        
        # Set tenure recommendation
        tenure_months = loan_details.get('loan_tenure', 36)
        
        self.recommendation = LoanRecommendation(
            approved=approved,
            recommended_amount=recommended_amount,
            maximum_amount=max_amount,
            interest_rate=final_rate,
            tenure_months=tenure_months,
            risk_premium=risk_premium,
            decision_reasoning=reasoning,
            conditions=conditions,
            warnings=warnings
        )
        
        return self.recommendation
    
    def _get_credit_rating(self, score: int) -> str:
        """Map score to credit rating."""
        if score >= 80:
            return 'AAA'
        elif score >= 65:
            return 'AA'
        elif score >= 50:
            return 'A'
        elif score >= 35:
            return 'BBB'
        else:
            return 'BB'
    
    def _get_risk_level(self, score: int, fraud_score: int) -> str:
        """Determine overall risk level."""
        if fraud_score > 60:
            return 'very_high'
        elif score >= 70 and fraud_score < 30:
            return 'low'
        elif score >= 50 and fraud_score < 50:
            return 'medium'
        elif score >= 35:
            return 'high'
        else:
            return 'very_high'
    
    def _should_approve(
        self, 
        score: int, 
        fraud_score: int,
        research_data: Optional[Dict]
    ) -> bool:
        """Determine if loan should be approved."""
        # High fraud score = automatic decline
        if fraud_score > 70:
            return False
        
        # Very low score = decline
        if score < 35:
            return False
        
        # Research red flags
        if research_data:
            risk_signals = research_data.get('risk_signals', [])
            # If multiple high-risk signals, decline
            high_risk_count = sum(1 for s in risk_signals if 'high' in s.lower() or 'severe' in s.lower())
            if high_risk_count >= 2:
                return False
        
        # Otherwise approve (possibly with conditions)
        return score >= 45
    
    def _generate_reasoning(
        self,
        company_name: str,
        score: int,
        rating: str,
        amount: float,
        rate: float,
        fraud_score: int,
        five_cs: Dict,
        research: Optional[Dict]
    ) -> List[str]:
        """Generate explainable reasoning for the decision."""
        reasoning = []
        
        # Overall assessment
        if score >= 70:
            reasoning.append(f"✓ Strong credit profile with score {score}/100 ({rating} rated)")
        elif score >= 50:
            reasoning.append(f"⚠ Moderate credit profile with score {score}/100 ({rating} rated)")
        else:
            reasoning.append(f"✗ Weak credit profile with score {score}/100 ({rating} rated)")
        
        # Five Cs factors
        if 'character' in five_cs:
            char = five_cs['character']
            if char['score'] >= 70:
                reasoning.append("✓ Good character: Clean credit history and compliance")
            elif char['score'] < 50:
                reasoning.append("✗ Character concerns: Credit history issues or litigation")
        
        if 'capacity' in five_cs:
            cap = five_cs['capacity']
            if cap['score'] >= 70:
                reasoning.append("✓ Strong capacity: Strong cash flow to service debt")
            elif cap['score'] < 50:
                reasoning.append("⚠ Capacity concerns: Limited debt servicing ability")
        
        if 'capital' in five_cs:
            cap = five_cs['capital']
            if cap['score'] >= 70:
                reasoning.append("✓ Good capital: Strong financial reserves")
        
        if 'collateral' in five_cs:
            col = five_cs['collateral']
            if col['score'] >= 60:
                reasoning.append("✓ Adequate collateral coverage")
            else:
                reasoning.append("⚠ Limited collateral security")
        
        # Fraud assessment
        if fraud_score > 50:
            reasoning.append(f"✗ Fraud risk elevated: Score {fraud_score}/100")
        else:
            reasoning.append(f"✓ Fraud risk acceptable: Score {fraud_score}/100")
        
        # Research findings
        if research:
            signals = research.get('risk_signals', [])
            if signals:
                reasoning.append(f"⚠ External risk signals: {len(signals)} factors identified")
        
        # Loan amount
        reasoning.append(f"📊 Recommended amount: ₹{amount:,.0f} at {rate:.2f}% p.a.")
        
        return reasoning
    
    def _generate_conditions(
        self,
        approved: bool,
        loan_details: Dict,
        collateral_value: float,
        recommended_amount: float,
        rate: float
    ) -> List[str]:
        """Generate conditions for approval."""
        conditions = []
        
        if not approved:
            return ["Application not approved - review required"]
        
        # Standard conditions
        conditions.append("Standard conditions apply")
        
        # Collateral conditions
        if collateral_value == 0:
            conditions.append("Personal guarantee required")
        
        # Rate conditions
        if rate > 12:
            conditions.append("Higher risk premium due to profile")
        
        # Amount conditions
        requested = loan_details.get('loan_amount', 0)
        if recommended_amount < requested:
            conditions.append(f"Amount reduced from ₹{requested:,.0f} to ₹{recommended_amount:,.0f}")
        
        # Monitoring
        if rate > 14:
            conditions.append("Quarterly financial review required")
            conditions.append("Monthly cash flow reporting")
        
        return conditions
    
    def _generate_warnings(
        self,
        five_cs: Dict,
        fraud_score: int,
        research: Optional[Dict]
    ) -> List[str]:
        """Generate warnings based on risk factors."""
        warnings = []
        
        # Five Cs warnings
        for c in ['character', 'capacity', 'capital', 'collateral', 'conditions']:
            if c in five_cs:
                score = five_cs[c]['score']
                if score < 40:
                    warnings.append(f"{c.title()} assessment: POOR ({score}/100)")
        
        # Fraud warnings
        if fraud_score > 40:
            warnings.append(f"Fraud risk elevated: {fraud_score}/100")
        
        # Research warnings
        if research:
            if research.get('litigation', {}).get('has_litigation'):
                cases = research['litigation'].get('total_cases', 0)
                warnings.append(f"Litigation pending: {cases} cases")
            
            if research.get('regulatory', {}).get('compliance_status') != 'CLEAN':
                warnings.append("Regulatory compliance issues")
        
        return warnings
    
    def generate_decision_summary(self) -> str:
        """Generate a text summary of the recommendation."""
        if not self.recommendation:
            return "No recommendation generated"
        
        rec = self.recommendation
        lines = []
        
        lines.append("=" * 60)
        lines.append("LOAN RECOMMENDATION SUMMARY")
        lines.append("=" * 60)
        lines.append("")
        
        # Decision
        if rec.approved:
            lines.append(f"✅ DECISION: APPROVED")
        else:
            lines.append(f"❌ DECISION: NOT APPROVED")
        
        lines.append("")
        
        # Key terms
        lines.append("RECOMMENDED TERMS:")
        lines.append(f"  Loan Amount: ₹{rec.recommended_amount:,.0f}")
        lines.append(f"  Maximum Possible: ₹{rec.maximum_amount:,.0f}")
        lines.append(f"  Interest Rate: {rec.interest_rate:.2f}% p.a.")
        lines.append(f"  Tenure: {rec.tenure_months} months")
        lines.append(f"  Risk Premium: {rec.risk_premium:.2f}%")
        
        lines.append("")
        lines.append("REASONING:")
        for r in rec.decision_reasoning:
            lines.append(f"  {r}")
        
        if rec.conditions:
            lines.append("")
            lines.append("CONDITIONS:")
            for c in rec.conditions:
                lines.append(f"  • {c}")
        
        if rec.warnings:
            lines.append("")
            lines.append("WARNINGS:")
            for w in rec.warnings:
                lines.append(f"  ⚠ {w}")
        
        return "\n".join(lines)


def get_recommendation(**kwargs) -> LoanRecommendation:
    """Convenience function to generate recommendation."""
    engine = RecommendationEngine()
    return engine.generate_recommendation(**kwargs)

