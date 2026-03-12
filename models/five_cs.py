"""
Five Cs of Credit Framework Module
Implements the classic Five Cs assessment methodology:
- Character (Willingness to repay)
- Capacity (Ability to repay)
- Capital (Financial strength)
- Collateral (Security for loan)
- Conditions (Economic environment)
"""

from typing import Dict, Any, List, Tuple
from dataclasses import dataclass


@dataclass
class CScore:
    """Individual C score."""
    name: str
    score: int  # 0-100
    weight: float
    factors: List[str]
    assessment: str  # Excellent, Good, Fair, Poor


class FiveCsScorer:
    """
    Five Cs of Credit Assessment.
    Evaluates creditworthiness using the traditional framework.
    """
    
    # Weights for each C (must sum to 1.0)
    WEIGHTS = {
        'character': 0.25,    # Willingness to repay
        'capacity': 0.25,     # Ability to repay
        'capital': 0.20,     # Financial strength
        'collateral': 0.15,  # Security
        'conditions': 0.15   # Economic environment
    }
    
    def __init__(self):
        self.scores = {}
        self.assessments = {}
        self.recommendations = {}
    
    def assess(
        self,
        company_name: str,
        fin_data: Dict[str, float],
        credit_history: Dict[str, Any],
        loan_details: Dict[str, Any],
        business_profile: Dict[str, Any],
        officer_notes_score: int = 0,
        research_data: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Perform Five Cs assessment.
        
        Args:
            company_name: Company name
            fin_data: Financial metrics
            credit_history: Credit history
            loan_details: Loan requirements
            business_profile: Business details
            officer_notes_score: Score adjustment from officer notes
            research_data: Research agent findings
            
        Returns:
            Complete Five Cs assessment
        """
        # Calculate each C
        character = self._assess_character(credit_history, research_data, officer_notes_score)
        capacity = self._assess_capacity(fin_data, loan_details, credit_history)
        capital = self._assess_capital(fin_data, credit_history)
        collateral = self._assess_collateral(loan_details, fin_data)
        conditions = self._assess_conditions(business_profile, research_data)
        
        self.scores = {
            'character': character,
            'capacity': capacity,
            'capital': capital,
            'collateral': collateral,
            'conditions': conditions
        }
        
        # Calculate weighted overall score
        overall_score = sum(
            self.scores[c].score * self.WEIGHTS[c] 
            for c in self.scores
        )
        
        return {
            'overall_score': int(overall_score),
            'character': self._format_cs('Character', character),
            'capacity': self._format_cs('Capacity', capacity),
            'capital': self._format_cs('Capital', capital),
            'collateral': self._format_cs('Collateral', collateral),
            'conditions': self._format_cs('Conditions', conditions),
            'weights': self.WEIGHTS,
            'breakdown': self.scores
        }
    
    def _assess_character(self, credit_history, research_data, officer_notes) -> CScore:
        """Assess Character - willingness to repay."""
        factors = []
        score = 70  # Base score
        
        # Credit history factors
        if credit_history.get('has_defaults'):
            score -= 30
            factors.append("Previous defaults: MAJOR CONCERN")
        else:
            score += 10
            factors.append("No previous defaults")
        
        if credit_history.get('has_previous_loans'):
            score += 5
            factors.append("Established credit history")
        
        tax_compliance = credit_history.get('tax_compliance', '').lower()
        if tax_compliance == 'compliant':
            score += 10
            factors.append("Tax compliance: Clean")
        elif tax_compliance == 'non_compliant':
            score -= 20
            factors.append("Tax compliance: Issues")
        
        # Research data
        if research_data:
            # News sentiment
            news = research_data.get('news', [])
            neg_count = sum(1 for n in news if n.get('sentiment') == 'negative')
            if neg_count >= 2:
                score -= 15
                factors.append(f"Negative news coverage ({neg_count} articles)")
            
            # Litigation
            litigation = research_data.get('litigation', {})
            if litigation.get('has_litigation'):
                high_sev = litigation.get('high_severity_cases', 0)
                score -= high_sev * 8
                factors.append(f"Litigation: {litigation.get('total_cases')} cases")
        
        # Officer notes adjustment
        score += officer_notes
        
        score = max(0, min(100, score))
        assessment = self._get_assessment(score)
        
        return CScore('Character', score, self.WEIGHTS['character'], factors, assessment)
    
    def _assess_capacity(self, fin_data, loan_details, credit_history) -> CScore:
        """Assess Capacity - ability to repay."""
        factors = []
        score = 70  # Base score
        
        # Debt service coverage
        de_ratio = fin_data.get('debt_to_equity', 1)
        if de_ratio < 0.5:
            score += 15
            factors.append(f"Low D/E ratio: {de_ratio:.2f}")
        elif de_ratio < 1.0:
            score += 5
            factors.append(f"Moderate D/E ratio: {de_ratio:.2f}")
        elif de_ratio > 2.0:
            score -= 20
            factors.append(f"High D/E ratio: {de_ratio:.2f}")
        
        # Profitability
        profit_margin = fin_data.get('profit_margin', 0)
        if profit_margin > 20:
            score += 15
            factors.append(f"Strong profit margin: {profit_margin:.1f}%")
        elif profit_margin > 10:
            score += 5
            factors.append(f"Adequate profit margin: {profit_margin:.1f}%")
        elif profit_margin < 5:
            score -= 15
            factors.append(f"Weak profit margin: {profit_margin:.1f}%")
        
        # Liquidity
        current_ratio = fin_data.get('current_ratio', 1.5)
        if current_ratio > 2.0:
            score += 10
            factors.append(f"Strong liquidity: {current_ratio:.2f}")
        elif current_ratio < 1.0:
            score -= 15
            factors.append(f"Weak liquidity: {current_ratio:.2f}")
        
        # Loan affordability
        loan_amount = loan_details.get('loan_amount', 0)
        revenue = fin_data.get('revenue', 1)
        if loan_amount > 0:
            loan_to_revenue = loan_amount / revenue
            if loan_to_revenue < 0.25:
                score += 10
                factors.append(f"Manageable loan: {loan_to_revenue:.0%} of revenue")
            elif loan_to_revenue > 1.0:
                score -= 20
                factors.append(f"High loan burden: {loan_to_revenue:.0%} of revenue")
        
        # Revenue size (ability to handle loan)
        if revenue < 10000000:  # < 1 crore
            score -= 10
            factors.append("Small revenue base")
        elif revenue > 100000000:  # > 10 crore
            score += 10
            factors.append("Large revenue base")
        
        score = max(0, min(100, score))
        assessment = self._get_assessment(score)
        
        return CScore('Capacity', score, self.WEIGHTS['capacity'], factors, assessment)
    
    def _assess_capital(self, fin_data, credit_history) -> CScore:
        """Assess Capital - financial strength."""
        factors = []
        score = 70  # Base score
        
        # Equity
        equity = fin_data.get('equity', 0)
        if equity <= 0:
            score -= 30
            factors.append("Negative/nil equity: CRITICAL")
        elif equity < 1000000:
            score -= 10
            factors.append("Low equity base")
        elif equity > 50000000:
            score += 15
            factors.append("Strong equity base")
        
        # Debt levels
        debt = fin_data.get('debt', 0)
        if debt > 0 and equity > 0:
            leverage = debt / equity
            if leverage < 0.5:
                score += 15
                factors.append(f"Low leverage: {leverage:.2f}")
            elif leverage > 2.0:
                score -= 20
                factors.append(f"High leverage: {leverage:.2f}")
        
        # Assets
        assets = fin_data.get('assets', 0)
        if assets > equity * 3:
            score += 10
            factors.append("Strong asset base")
        
        # Growth indicators
        roe = fin_data.get('roe', 0)
        if roe > 15:
            score += 10
            factors.append(f"Strong ROE: {roe:.1f}%")
        elif roe < 5:
            score -= 10
            factors.append(f"Weak ROE: {roe:.1f}%")
        
        # Credit history
        if credit_history.get('has_previous_loans'):
            score += 5
            factors.append("Established banking relationship")
        
        score = max(0, min(100, score))
        assessment = self._get_assessment(score)
        
        return CScore('Capital', score, self.WEIGHTS['capital'], factors, assessment)
    
    def _assess_collateral(self, loan_details, fin_data) -> CScore:
        """Assess Collateral - security for loan."""
        factors = []
        score = 50  # Base score (starts lower as collateral is secondary)
        
        collateral_type = loan_details.get('collateral_type', 'No Collateral')
        collateral_value = loan_details.get('collateral_value', 0)
        loan_amount = loan_details.get('loan_amount', 1)
        
        if collateral_type == 'No Collateral':
            score -= 20
            factors.append("No collateral offered")
        elif 'Real Estate' in collateral_type:
            score += 25
            factors.append("Real estate collateral: STRONG")
            if collateral_value > 0:
                coverage = collateral_value / loan_amount
                if coverage > 1.5:
                    score += 10
                    factors.append(f"High coverage: {coverage:.0%}")
                elif coverage < 1.0:
                    score -= 10
                    factors.append(f"Insufficient coverage: {coverage:.0%}")
        elif collateral_type in ['Fixed Deposits', 'Shares/Securities']:
            score += 20
            factors.append(f"{collateral_type}: Liquid collateral")
        elif collateral_type == 'Personal Guarantee':
            score += 10
            factors.append("Personal guarantee offered")
        elif collateral_type in ['Equipment', 'Vehicle']:
            score += 15
            factors.append(f"{collateral_type}: Equipment collateral")
        
        score = max(0, min(100, score))
        assessment = self._get_assessment(score)
        
        return CScore('Collateral', score, self.WEIGHTS['collateral'], factors, assessment)
    
    def _assess_conditions(self, business_profile, research_data) -> CScore:
        """Assess Conditions - economic environment."""
        factors = []
        score = 70  # Base score
        
        # Industry
        industry = business_profile.get('industry', '').lower()
        high_risk_industries = ['real estate', 'gaming', 'cryptocurrency', 'aviation']
        low_risk_industries = ['manufacturing', 'utilities', 'healthcare', 'it services']
        
        if industry in high_risk_industries:
            score -= 15
            factors.append(f"Industry: {industry.upper()} - HIGH RISK")
        elif industry in low_risk_industries:
            score += 10
            factors.append(f"Industry: {industry.upper()} - STABLE")
        
        # Years in business
        years = business_profile.get('years_in_business', 0)
        if years >= 10:
            score += 10
            factors.append(f"Established: {years} years")
        elif years < 3:
            score -= 10
            factors.append(f"New business: {years} years")
        
        # Geographic presence
        geo = business_profile.get('geographic_presence', 'Local')
        if geo == 'International':
            score += 5
            factors.append("International presence")
        elif geo == 'Local':
            score -= 5
            factors.append("Local operations only")
        
        # Research - sector headwinds
        if research_data:
            headwinds = research_data.get('sector_headwinds', [])
            if headwinds and 'No specific' not in headwinds[0]:
                score -= len(headwinds) * 3
                factors.append(f"Sector headwinds: {len(headwinds)} factors")
            
            # Regulatory
            regulatory = research_data.get('regulatory', {})
            if regulatory.get('compliance_status') != 'CLEAN':
                score -= 15
                factors.append(f"Regulatory: {regulatory.get('compliance_status')}")
        
        # Economic conditions (simulated)
        # In production, this would come from economic data APIs
        score = max(0, min(100, score))
        assessment = self._get_assessment(score)
        
        return CScore('Conditions', score, self.WEIGHTS['conditions'], factors, assessment)
    
    def _get_assessment(self, score: int) -> str:
        """Get assessment label for score."""
        if score >= 80:
            return "Excellent"
        elif score >= 60:
            return "Good"
        elif score >= 40:
            return "Fair"
        else:
            return "Poor"
    
    def _format_cs(self, name: str, cs: CScore) -> Dict[str, Any]:
        """Format C score for output."""
        return {
            'name': name,
            'score': cs.score,
            'weight': cs.weight,
            'assessment': cs.assessment,
            'factors': cs.factors,
            'weighted_contribution': cs.score * cs.weight
        }


def assess_five_cs(**kwargs) -> Dict[str, Any]:
    """Convenience function for Five Cs assessment."""
    scorer = FiveCsScorer()
    return scorer.assess(**kwargs)

