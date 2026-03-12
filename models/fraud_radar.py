"""
Fraud Detection Module
Analyzes financial data, external intelligence, director info, and credit history for fraud risk assessment.
"""

from typing import Dict, Any, List, Tuple
import random


class FraudRadar:
    """Detects potential fraud signals in credit applications."""
    
    # Fraud risk weights
    FRAUD_INDICATORS = {
        'high_debt_low_equity': 25,
        'negative_equity': 30,
        'suspicious_growth': 15,
        'related_party_risk': 20,
        'adverse_media': 10,
        'director_history': 15,
        'credit_history_risk': 20,
        'loan_purpose_risk': 10
    }
    
    def __init__(self):
        self.fraud_score = 0
        self.red_flags = []
        self.suspicious_entities = []
    
    def evaluate(self, fin_data: Dict[str, float], 
                 intel: Dict[str, Any],
                 director_info: Dict[str, Any] = None,
                 credit_history: Dict[str, Any] = None,
                 loan_details: Dict[str, Any] = None) -> Tuple[int, List[str]]:
        """
        Evaluate fraud risk based on financial data, intelligence, and additional inputs.
        
        Args:
            fin_data: Financial metrics dictionary
            intel: External intelligence data
            director_info: Director/management information
            credit_history: Credit history information
            loan_details: Loan purpose and details
            
        Returns:
            Tuple of (fraud_score, list of suspicious entities)
        """
        # Initialize defaults
        if director_info is None:
            director_info = {}
        if credit_history is None:
            credit_history = {}
        if loan_details is None:
            loan_details = {}
        
        try:
            self.fraud_score = 0
            self.red_flags = []
            self.suspicious_entities = []
            
            # === FINANCIAL RISK CHECKS ===
            
            # Check for high debt to equity
            de_ratio = fin_data.get('debt_to_equity', 0)
            if de_ratio > 2.0:
                self.fraud_score += self.FRAUD_INDICATORS['high_debt_low_equity']
                self.red_flags.append(f"Extremely high debt-to-equity ratio: {de_ratio:.2f}")
            
            # Check for negative equity
            equity = fin_data.get('equity', 0)
            if equity <= 0:
                self.fraud_score += self.FRAUD_INDICATORS['negative_equity']
                self.red_flags.append("Negative or zero shareholder equity")
            
            # Check for suspicious growth patterns
            profit_margin = fin_data.get('profit_margin', 0)
            if profit_margin > 50:
                self.fraud_score += self.FRAUD_INDICATORS['suspicious_growth']
                self.red_flags.append(f"Unusually high profit margin: {profit_margin:.1f}%")
            
            # Check external intelligence for related party risk
            if intel.get('related_party_concerns'):
                self.fraud_score += self.FRAUD_INDICATORS['related_party_risk']
                self.red_flags.append("Related party concerns identified")
                self.suspicious_entities.extend(intel.get('related_parties', []))
            
            # Check for adverse media
            if intel.get('adverse_media'):
                self.fraud_score += self.FRAUD_INDICATORS['adverse_media']
                self.red_flags.append("Adverse media coverage found")
                self.suspicious_entities.extend(intel.get('negative_mentions', []))
            
            # Check regulatory alerts
            if intel.get('regulatory_alerts'):
                self.fraud_score += 15
                self.red_flags.append(f"Regulatory alerts: {intel.get('regulatory_alerts')}")
            
            # Additional financial checks
            debt = fin_data.get('debt', 0)
            assets = fin_data.get('assets', 0)
            if assets > 0 and debt > assets:
                self.fraud_score += 20
                self.red_flags.append("Debt exceeds total assets")
            
            # === DIRECTOR/MANAGEMENT RISK CHECKS ===
            
            # Check for related party transactions
            if director_info.get('related_party_transactions', False):
                self.fraud_score += self.FRAUD_INDICATORS['related_party_risk']
                self.red_flags.append("Related party transactions reported - requires verification")
            
            # Low experience check
            avg_experience = director_info.get('avg_experience_years', 0)
            if avg_experience > 0 and avg_experience < 2:
                self.fraud_score += 10
                self.red_flags.append("Directors with limited industry experience")
            
            # === CREDIT HISTORY RISK CHECKS ===
            
            # Check for previous defaults
            if credit_history.get('has_defaults', False):
                self.fraud_score += self.FRAUD_INDICATORS['credit_history_risk']
                self.red_flags.append("Previous loan default history detected")
            
            # Tax compliance check
            tax_compliance = credit_history.get('tax_compliance', 'unknown')
            if tax_compliance == 'non_compliant':
                self.fraud_score += 25
                self.red_flags.append("Tax compliance issues - high risk indicator")
            elif tax_compliance == 'pending':
                self.fraud_score += 10
                self.red_flags.append("Tax compliance status pending verification")
            
            # === LOAN PURPOSE RISK CHECKS ===
            
            loan_purpose = loan_details.get('loan_purpose', '').lower()
            high_risk_purposes = ['refinancing', 'debt_consolidation', 'working_capital_shortage']
            
            if loan_purpose in high_risk_purposes:
                self.fraud_score += self.FRAUD_INDICATORS['loan_purpose_risk']
                self.red_flags.append(f"Loan purpose '{loan_purpose}' indicates potential financial stress")
            
            # Check loan amount vs company size
            loan_amount = loan_details.get('loan_amount', 0)
            if loan_amount > 0 and equity > 0:
                loan_to_equity = loan_amount / equity
                if loan_to_equity > 2.0:
                    self.fraud_score += 15
                    self.red_flags.append(f"Loan amount significantly exceeds equity ({loan_to_equity:.1f}x)")
            
            # === LEGAL CHECKS FROM INTELLIGENCE ===
            
            legal_data = intel.get('legal_issues', {})
            if legal_data.get('has_litigation'):
                severity = legal_data.get('severity', 'LOW')
                if severity == 'HIGH':
                    self.fraud_score += 25
                    self.red_flags.append("High-severity litigation pending")
                elif severity == 'MEDIUM':
                    self.fraud_score += 15
                    self.red_flags.append("Active litigation cases found")
            
            # Regulatory status
            regulatory_data = intel.get('regulatory_status', {})
            reg_status = regulatory_data.get('status', 'CLEAN')
            if reg_status == 'VIOLATION':
                self.fraud_score += 30
                self.red_flags.append("Regulatory violations detected")
            elif reg_status == 'WARNING':
                self.fraud_score += 15
                self.red_flags.append("Regulatory warnings on record")
            
            # === CAP SCORE ===
            
            # Cap the score at 100
            self.fraud_score = min(100, self.fraud_score)
            
            return self.fraud_score, self.suspicious_entities
            
        except Exception as e:
            print(f"Error in fraud evaluation: {e}")
            return 0, []
    
    def get_fraud_level(self) -> Tuple[str, str]:
        """Get fraud risk level based on score."""
        if self.fraud_score >= 70:
            return ("HIGH", "red")
        elif self.fraud_score >= 40:
            return ("MEDIUM", "orange")
        else:
            return ("LOW", "green")
    
    def get_red_flags_report(self) -> str:
        """Generate a formatted report of red flags."""
        if not self.red_flags:
            return "No significant red flags detected."
        
        report = "🚨 RED FLAGS DETECTED:\n"
        for i, flag in enumerate(self.red_flags, 1):
            report += f"  {i}. {flag}\n"
        
        if self.suspicious_entities:
            report += "\n👤 SUSPICIOUS ENTITIES:\n"
            for entity in self.suspicious_entities:
                report += f"  - {entity}\n"
        
        return report


def evaluate(fin_data: Dict[str, float], 
             intel: Dict[str, Any],
             director_info: Dict[str, Any] = None,
             credit_history: Dict[str, Any] = None,
             loan_details: Dict[str, Any] = None) -> Tuple[int, List[str]]:
    """
    Convenience function to evaluate fraud risk.
    
    Args:
        fin_data: Financial metrics dictionary
        intel: External intelligence data
        director_info: Director/management information
        credit_history: Credit history information
        loan_details: Loan details
        
    Returns:
        Tuple of (fraud_score, suspicious_entities)
    """
    radar = FraudRadar()
    return radar.evaluate(fin_data, intel, director_info, credit_history, loan_details)

