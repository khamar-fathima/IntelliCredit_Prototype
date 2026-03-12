"""
Credit Scoring Module
Calculates credit scores based on financial data, risk signals, loan details, and business profile.
"""

from typing import Dict, Any, List, Tuple


class CreditScorer:
    """Calculates credit scores with explainability."""
    
    # Score weights for different factors
    WEIGHTS = {
        'debt_to_equity': 0.20,
        'profit_margin': 0.15,
        'liquidity': 0.15,
        'leverage': 0.15,
        'growth': 0.10,
        'loan_affordability': 0.10,
        'business_profile': 0.10,
        'credit_history': 0.05
    }
    
    def __init__(self):
        self.score = 0
        self.factors = []
    
    def calculate_credit_score(self, fin_data: Dict[str, float], 
                                risk_signal: float = 0.0,
                                loan_details: Dict[str, Any] = None,
                                business_profile: Dict[str, Any] = None,
                                credit_history: Dict[str, Any] = None) -> int:
        """
        Calculate credit score based on financial metrics and additional inputs.
        
        Args:
            fin_data: Financial metrics dictionary
            risk_signal: External risk signal (0-100)
            loan_details: Loan amount, purpose, tenure
            business_profile: Industry, years in operation, employees
            credit_history: Previous loans, defaults, tax compliance
        """
        try:
            # Initialize optional parameters
            if loan_details is None:
                loan_details = {}
            if business_profile is None:
                business_profile = {}
            if credit_history is None:
                credit_history = {}
            
            # Base financial scores
            de_score = self._score_debt_to_equity(fin_data.get('debt_to_equity', 1.0))
            pm_score = self._score_profit_margin(fin_data.get('profit_margin', 0))
            liq_score = self._score_liquidity(fin_data)
            lev_score = self._score_leverage(fin_data)
            growth_score = self._score_growth(fin_data)
            
            # New scoring factors
            loan_score = self._score_loan_affordability(fin_data, loan_details)
            business_score = self._score_business_profile(business_profile)
            history_score = self._score_credit_history(credit_history)
            
            self.factors = [
                ('Debt-to-Equity', de_score),
                ('Profit Margin', pm_score),
                ('Liquidity', liq_score),
                ('Leverage', lev_score),
                ('Growth Trend', growth_score),
                ('Loan Affordability', loan_score),
                ('Business Profile', business_score),
                ('Credit History', history_score)
            ]
            
            # Calculate weighted score
            weighted_score = (
                de_score * self.WEIGHTS['debt_to_equity'] +
                pm_score * self.WEIGHTS['profit_margin'] +
                liq_score * self.WEIGHTS['liquidity'] +
                lev_score * self.WEIGHTS['leverage'] +
                growth_score * self.WEIGHTS['growth'] +
                loan_score * self.WEIGHTS['loan_affordability'] +
                business_score * self.WEIGHTS['business_profile'] +
                history_score * self.WEIGHTS['credit_history']
            )
            
            # Apply risk penalty
            risk_penalty = (risk_signal / 100) * 20
            final_score = max(0, min(100, weighted_score - risk_penalty))
            
            self.score = int(final_score)
            return self.score
            
        except Exception as e:
            import logging
            logging.warning(f"Error calculating credit score: {e}")
            return 50
    
    def _score_debt_to_equity(self, de_ratio: float) -> float:
        if de_ratio <= 0.3:
            return 90
        elif de_ratio <= 0.6:
            return 75
        elif de_ratio <= 1.0:
            return 60
        elif de_ratio <= 1.5:
            return 40
        else:
            return 20
    
    def _score_profit_margin(self, margin: float) -> float:
        if margin >= 20:
            return 90
        elif margin >= 15:
            return 75
        elif margin >= 10:
            return 60
        elif margin >= 5:
            return 40
        else:
            return 20
    
    def _score_liquidity(self, fin_data: Dict[str, float]) -> float:
        # Try current_ratio first, then calculate from assets/liabilities
        current_ratio = fin_data.get('current_ratio')
        if current_ratio is None:
            assets = fin_data.get('assets', 1)
            liabilities = fin_data.get('liabilities', 1)
            if liabilities == 0:
                current_ratio = 1.5
            else:
                current_ratio = assets / liabilities
        
        if current_ratio >= 2.0:
            return 90
        elif current_ratio >= 1.5:
            return 75
        elif current_ratio >= 1.0:
            return 60
        elif current_ratio >= 0.5:
            return 40
        else:
            return 20
    
    def _score_leverage(self, fin_data: Dict[str, float]) -> float:
        debt = fin_data.get('debt', 0)
        equity = fin_data.get('equity', 1)
        
        if equity == 0:
            return 30
        
        leverage = debt / equity
        if leverage <= 0.5:
            return 90
        elif leverage <= 1.0:
            return 70
        elif leverage <= 1.5:
            return 50
        elif leverage <= 2.0:
            return 30
        else:
            return 15
    
    def _score_growth(self, fin_data: Dict[str, float]) -> float:
        # Try ROE first, then calculate from profit/revenue
        roe = fin_data.get('roe')
        if roe is None:
            profit = fin_data.get('profit', 0)
            revenue = fin_data.get('revenue', 1)
            if revenue == 0:
                roe = 0
            else:
                roe = (profit / revenue) * 100
        
        if roe >= 15:
            return 90
        elif roe >= 10:
            return 75
        elif roe >= 5:
            return 55
        elif roe >= 0:
            return 35
        else:
            return 15
    
    def _score_loan_affordability(self, fin_data: Dict[str, float], 
                                   loan_details: Dict[str, Any]) -> float:
        """Score based on loan amount relative to financial capacity."""
        loan_amount = loan_details.get('loan_amount', 0)
        if loan_amount <= 0:
            return 70  # Neutral if no loan
        
        revenue = fin_data.get('revenue', 1)
        profit = fin_data.get('profit', 0)
        equity = fin_data.get('equity', 1)
        
        if revenue == 0:
            return 30
        
        # Loan to revenue ratio
        loan_to_revenue = loan_amount / revenue
        if loan_to_revenue <= 0.1:
            score = 90
        elif loan_to_revenue <= 0.25:
            score = 75
        elif loan_to_revenue <= 0.5:
            score = 55
        elif loan_to_revenue <= 1.0:
            score = 35
        else:
            score = 15
        
        # Adjust based on profit coverage
        if profit > 0:
            years_to_repay = loan_amount / profit
            if years_to_repay <= 2:
                score = min(90, score + 10)
            elif years_to_repay > 5:
                score = max(20, score - 15)
        
        return score
    
    def _score_business_profile(self, business_profile: Dict[str, Any]) -> float:
        """Score based on business characteristics."""
        if not business_profile:
            return 60  # Default neutral score
        
        score = 60
        industry = business_profile.get('industry', '')
        years_in_business = business_profile.get('years_in_business', 0)
        employees = business_profile.get('employees', 0)
        
        # Industry risk factors
        high_risk_industries = ['real_estate', 'construction', 'gaming', 'cryptocurrency']
        low_risk_industries = ['manufacturing', 'it_services', 'healthcare', 'utilities']
        
        if industry in high_risk_industries:
            score -= 15
        elif industry in low_risk_industries:
            score += 10
        
        # Years in business bonus
        if years_in_business >= 10:
            score += 15
        elif years_in_business >= 5:
            score += 10
        elif years_in_business >= 3:
            score += 5
        elif years_in_business < 1:
            score -= 10
        
        # Employee count (stability indicator)
        if employees >= 100:
            score += 10
        elif employees >= 50:
            score += 5
        elif employees < 10:
            score -= 5
        
        return max(0, min(100, score))
    
    def _score_credit_history(self, credit_history: Dict[str, Any]) -> float:
        """Score based on credit history."""
        if not credit_history:
            return 60  # Default neutral
        
        score = 70
        
        # Previous loans history
        has_previous_loans = credit_history.get('has_previous_loans', None)
        if has_previous_loans is True:
            score += 10  # Established credit history
        elif has_previous_loans is False:
            score -= 5  # No credit history
        
        # Default history
        has_defaults = credit_history.get('has_defaults', False)
        if has_defaults:
            score -= 30
        else:
            score += 10
        
        # Tax compliance
        tax_compliance = credit_history.get('tax_compliance', 'unknown')
        if tax_compliance == 'compliant':
            score += 10
        elif tax_compliance == 'non_compliant':
            score -= 20
        
        return max(0, min(100, score))
    
    def explain_credit_score(self, fin_data: Dict[str, float], 
                            risk_signal: float = 0.0,
                            loan_details: Dict[str, Any] = None,
                            business_profile: Dict[str, Any] = None,
                            credit_history: Dict[str, Any] = None) -> List[str]:
        """Generate explanations for the credit score."""
        explanations = []
        
        # Initialize defaults
        if loan_details is None:
            loan_details = {}
        if business_profile is None:
            business_profile = {}
        if credit_history is None:
            credit_history = {}
        
        de = fin_data.get('debt_to_equity', 0)
        if de <= 0.6:
            explanations.append("✓ Low debt-to-equity ratio indicates strong financial health")
        elif de <= 1.0:
            explanations.append("⚠ Moderate debt levels - manageable leverage")
        else:
            explanations.append("✗ High debt-to-equity ratio increases default risk")
        
        pm = fin_data.get('profit_margin', 0)
        if pm >= 15:
            explanations.append("✓ Strong profit margins demonstrate operational efficiency")
        elif pm >= 10:
            explanations.append("⚠ Adequate profit margins but room for improvement")
        else:
            explanations.append("✗ Low profit margins may indicate operational challenges")
        
        # Liquidity check
        current_ratio = fin_data.get('current_ratio')
        if current_ratio is None:
            assets = fin_data.get('assets', 0)
            liabilities = fin_data.get('liabilities', 1)
            if liabilities > 0:
                current_ratio = assets / liabilities
        
        if current_ratio:
            if current_ratio >= 1.5:
                explanations.append("✓ Strong liquidity position for meeting obligations")
            elif current_ratio >= 1.0:
                explanations.append("⚠ Adequate liquidity - monitor working capital")
            else:
                explanations.append("✗ Tight liquidity may strain short-term finances")
        
        # Loan-specific explanations
        loan_amount = loan_details.get('loan_amount', 0)
        if loan_amount > 0:
            revenue = fin_data.get('revenue', 1)
            loan_to_revenue = loan_amount / revenue if revenue > 0 else 0
            if loan_to_revenue <= 0.25:
                explanations.append(f"✓ Loan amount ({loan_to_revenue:.0%} of revenue) is manageable")
            elif loan_to_revenue <= 0.5:
                explanations.append(f"⚠ Loan amount ({loan_to_revenue:.0%} of revenue) is moderate")
            else:
                explanations.append(f"✗ High loan-to-revenue ratio ({loan_to_revenue:.0%}) may be risky")
        
        # Business profile explanations
        years_in_business = business_profile.get('years_in_business', 0)
        if years_in_business >= 5:
            explanations.append(f"✓ {years_in_business} years in business indicates established operations")
        elif years_in_business > 0:
            explanations.append(f"⚠ Relatively new business ({years_in_business} years) - monitor closely")
        
        # Credit history explanations
        if credit_history.get('has_defaults'):
            explanations.append("✗ Previous default history is a significant risk factor")
        elif credit_history.get('has_previous_loans'):
            explanations.append("✓ Established credit history with previous loans")
        
        tax_status = credit_history.get('tax_compliance', 'unknown')
        if tax_status == 'compliant':
            explanations.append("✓ Tax compliance verified")
        elif tax_status == 'non_compliant':
            explanations.append("✗ Tax compliance issues detected")
        
        # Risk signal explanation
        if risk_signal > 50:
            explanations.append("⚠ External risk signals detected - additional due diligence recommended")
        elif risk_signal > 25:
            explanations.append("⚠ Minor external risk factors identified")
        else:
            explanations.append("✓ No significant external risk factors found")
        
        # Final recommendation
        if self.score >= 70:
            explanations.append("★ RECOMMENDATION: Approve credit - Strong credit profile")
        elif self.score >= 50:
            explanations.append("★ RECOMMENDATION: Conditional approval - Moderate risk")
        else:
            explanations.append("★ RECOMMENDATION: Decline - High risk profile")
        
        return explanations
    
    def get_risk_category(self) -> Tuple[str, str]:
        """Get risk category based on score."""
        if self.score >= 70:
            return ("Low Risk", "green")
        elif self.score >= 50:
            return ("Medium Risk", "orange")
        else:
            return ("High Risk", "red")


def calculate_credit_score(fin_data: Dict[str, float], 
                           risk_signal: float = 0.0,
                           loan_details: Dict[str, Any] = None,
                           business_profile: Dict[str, Any] = None,
                           credit_history: Dict[str, Any] = None) -> int:
    """Convenience function to calculate credit score."""
    scorer = CreditScorer()
    return scorer.calculate_credit_score(fin_data, risk_signal, loan_details, 
                                         business_profile, credit_history)


def explain_credit_score(fin_data: Dict[str, float], 
                        risk_signal: float = 0.0,
                        loan_details: Dict[str, Any] = None,
                        business_profile: Dict[str, Any] = None,
                        credit_history: Dict[str, Any] = None) -> List[str]:
    """Convenience function to get credit score explanation."""
    scorer = CreditScorer()
    scorer.calculate_credit_score(fin_data, risk_signal, loan_details, 
                                  business_profile, credit_history)
    return scorer.explain_credit_score(fin_data, risk_signal, loan_details,
                                       business_profile, credit_history)

