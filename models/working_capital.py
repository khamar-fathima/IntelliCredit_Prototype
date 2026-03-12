"""
Working Capital Analysis Module for Indian Corporate Lending
Analyzes operating cycle, working capital requirements, and liquidity metrics
specific to Indian business context.
"""

import re
from typing import Dict, Any, List, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class WorkingCapitalAnalysis:
    """Working capital analysis results."""
    operating_cycle_days: float  # Days
    working_capital_requirement: float
    current_working_capital: float
    working_capital_gap: float
    working_capital_turnover: float
    current_ratio: float
    quick_ratio: float
    cash_conversion_cycle: float
    analysis_summary: List[str]
    risk_flags: List[str]
    recommendation: str


class WorkingCapitalAnalyzer:
    """
    Working Capital and Liquidity Analysis for Indian Companies.
    
    Key metrics for Indian corporate lending:
    - Operating Cycle (Debtors + Inventory - Creditors)
    - Current Ratio (>1.5 is generally acceptable)
    - Quick Ratio (>1.0 is preferred)
    - Working Capital Gap analysis
    """
    
    # Industry benchmarks (days) for Indian companies
    INDUSTRY_BENCHMARKS = {
        'manufacturing': {
            'debtors': 45,
            'inventory': 60,
            'creditors': 30,
            'operating_cycle': 75
        },
        'trading': {
            'debtors': 30,
            'inventory': 30,
            'creditors': 45,
            'operating_cycle': 15
        },
        'it_services': {
            'debtors': 60,
            'inventory': 0,
            'creditors': 30,
            'operating_cycle': 30
        },
        'construction': {
            'debtors': 90,
            'inventory': 45,
            'creditors': 60,
            'operating_cycle': 75
        },
        'textile': {
            'debtors': 45,
            'inventory': 90,
            'creditors': 45,
            'operating_cycle': 90
        },
        'retail': {
            'debtors': 15,
            'inventory': 45,
            'creditors': 30,
            'operating_cycle': 30
        },
        'healthcare': {
            'debtors': 30,
            'inventory': 30,
            'creditors': 45,
            'operating_cycle': 15
        },
        'default': {
            'debtors': 45,
            'inventory': 45,
            'creditors': 30,
            'operating_cycle': 60
        }
    }
    
    def __init__(self):
        self.analysis: Optional[WorkingCapitalAnalysis] = None
    
    def analyze(
        self,
        fin_data: Dict[str, float],
        industry: str = 'manufacturing',
        loan_amount: float = 0,
        bank_statement: Dict[str, Any] = None
    ) -> WorkingCapitalAnalysis:
        """
        Perform working capital analysis.
        
        Args:
            fin_data: Financial metrics including:
                - revenue (annual)
                - cost_of_goods_sold (or derived)
                - current_assets
                - current_liabilities
                - cash_and_equivalents
                - accounts_receivable (debtors)
                - inventory
                - accounts_payable (creditors)
            industry: Industry sector for benchmarking
            loan_amount: Requested loan amount
            bank_statement: Bank statement data for validation
            
        Returns:
            WorkingCapitalAnalysis object
        """
        # Extract/derive key metrics
        revenue = fin_data.get('revenue', 0)
        cogs = fin_data.get('cost_of_goods_sold') or self._derive_cogs(fin_data)
        
        # Current assets components
        current_assets = fin_data.get('current_assets', fin_data.get('assets', 0) * 0.4)
        cash = fin_data.get('cash_and_equivalents', current_assets * 0.15)
        receivables = fin_data.get('accounts_receivable') or self._derive_receivables(revenue)
        inventory = fin_data.get('inventory') or self._derive_inventory(cogs)
        
        # Current liabilities components
        current_liabilities = fin_data.get('current_liabilities', fin_data.get('liabilities', 0) * 0.6)
        payables = fin_data.get('accounts_payable') or self._derive_payables(cogs)
        
        # Calculate metrics
        # Convert to daily
        days_in_year = 365
        daily_sales = revenue / days_in_year
        daily_cogs = cogs / days_in_year
        
        # Calculate components (in days)
        receivables_days = (receivables / daily_sales) if daily_sales > 0 else 0
        inventory_days = (inventory / daily_cogs) if daily_cogs > 0 else 0
        payables_days = (payables / daily_cogs) if daily_cogs > 0 else 0
        
        # Operating cycle and Cash Conversion Cycle
        operating_cycle = receivables_days + inventory_days
        cash_conversion_cycle = operating_cycle - payables_days
        
        # Working capital calculations
        gross_working_capital = receivables + inventory
        net_working_capital = current_assets - current_liabilities
        
        # Working capital requirement (permanent + variable)
        # For Indian companies, we use: (Receivables + Inventory - Creditors)
        wc_requirement = gross_working_capital - payables
        
        # Current and Quick ratios
        current_ratio = current_assets / current_liabilities if current_liabilities > 0 else 0
        quick_ratio = (current_assets - inventory) / current_liabilities if current_liabilities > 0 else 0
        
        # Working capital turnover
        wc_turnover = revenue / wc_requirement if wc_requirement > 0 else 0
        
        # Calculate working capital gap
        wc_gap = wc_requirement - net_working_capital
        
        # Generate analysis summary and risk flags
        summary = []
        risk_flags = []
        
        # Industry benchmark comparison
        benchmark = self.INDUSTRY_BENCHMARKS.get(industry, self.INDUSTRY_BENCHMARKS['default'])
        
        # Operating cycle analysis
        if operating_cycle > benchmark['operating_cycle'] * 1.5:
            risk_flags.append(f"Operating cycle ({operating_cycle:.0f} days) significantly exceeds industry benchmark ({benchmark['operating_cycle']} days)")
        elif operating_cycle > benchmark['operating_cycle']:
            summary.append(f"Operating cycle ({operating_cycle:.0f} days) slightly above industry norm")
        else:
            summary.append(f"Operating cycle ({operating_cycle:.0f} days) within healthy range")
        
        # Current ratio analysis
        if current_ratio < 1.0:
            risk_flags.append(f"Current ratio ({current_ratio:.2f}) below 1.0 - potential liquidity crunch")
        elif current_ratio < 1.25:
            risk_flags.append(f"Current ratio ({current_ratio:.2f}) below ideal - monitor closely")
        elif current_ratio > 3.0:
            summary.append("Very high current ratio - may indicate inefficient asset utilization")
        else:
            summary.append(f"Current ratio ({current_ratio:.2f}) is healthy")
        
        # Quick ratio analysis
        if quick_ratio < 0.8:
            risk_flags.append(f"Quick ratio ({quick_ratio:.2f}) below 0.8 - liquidity concern")
        elif quick_ratio < 1.0:
            risk_flags.append(f"Quick ratio ({quick_ratio:.2f}) acceptable but not ideal")
        else:
            summary.append(f"Quick ratio ({quick_ratio:.2f}) indicates good short-term liquidity")
        
        # Working capital gap
        if wc_gap > 0:
            if wc_gap > revenue * 0.2:
                risk_flags.append(f"Large working capital gap (₹{wc_gap:,.0f}) - high financing need")
            else:
                summary.append(f"Working capital gap (₹{wc_gap:,.0f}) is manageable")
        else:
            summary.append("Negative working capital gap - company has surplus WC")
        
        # Receivables analysis
        if receivables_days > benchmark['debtors'] * 1.5:
            risk_flags.append(f"High receivables ({receivables_days:.0f} days) - collection issues")
        
        # Inventory analysis
        if inventory_days > benchmark['inventory'] * 1.5:
            risk_flags.append(f"High inventory ({inventory_days:.0f} days) - slow-moving stock")
        
        # Cross-validate with bank statement if available
        if bank_statement:
            bank_validation = self._validate_with_bank(bank_statement, receivables, inventory, payables)
            risk_flags.extend(bank_validation.get('risk_flags', []))
        
        # Determine recommendation
        if len(risk_flags) >= 3:
            recommendation = "ENHANCED DUE DILIGENCE - Multiple working capital concerns"
        elif any('liquidity crunch' in flag.lower() for flag in risk_flags):
            recommendation = "CONDITIONAL - Address liquidity concerns before approval"
        elif len(risk_flags) <= 1 and current_ratio >= 1.25:
            recommendation = "APPROVE - Healthy working capital position"
        else:
            recommendation = "PROCEED WITH CAUTION - Monitor working capital metrics"
        
        self.analysis = WorkingCapitalAnalysis(
            operating_cycle_days=round(operating_cycle, 1),
            working_capital_requirement=round(wc_requirement, 2),
            current_working_capital=round(net_working_capital, 2),
            working_capital_gap=round(wc_gap, 2),
            working_capital_turnover=round(wc_turnover, 2),
            current_ratio=round(current_ratio, 2),
            quick_ratio=round(quick_ratio, 2),
            cash_conversion_cycle=round(cash_conversion_cycle, 1),
            analysis_summary=summary,
            risk_flags=risk_flags,
            recommendation=recommendation
        )
        
        return self.analysis
    
    def _derive_cogs(self, fin_data: Dict[str, float]) -> float:
        """Derive Cost of Goods Sold from financial data."""
        revenue = fin_data.get('revenue', 0)
        profit = fin_data.get('profit', 0)
        
        # COGS = Revenue - Gross Profit (approximate)
        # Assuming gross profit margin of 20-30%
        gross_profit = revenue * 0.25  # Default 25% gross margin
        cogs = revenue - gross_profit
        
        return cogs
    
    # Extracted receivables days from revenue
    def _derive_receivables(self, revenue: float) -> float:
        """Estimate receivables from revenue (45 days receivable)"""
        return revenue * (45 / 365)
    
    # Extracted inventory from COGS
    def _derive_inventory(self, cogs: float) -> float:
        """Estimate inventory from COGS (60 days inventory)"""
        return cogs * (60 / 365)
    
    # Extracted payables from COGS
    def _derive_payables(self, cogs: float) -> float:
        """Estimate payables from COGS (30 days payable)"""
        return cogs * (30 / 365)
    
    def _validate_with_bank(
        self,
        bank_statement: Dict[str, Any],
        receivables: float,
        inventory: float,
        payables: float
    ) -> Dict[str, Any]:
        """Validate working capital with bank statement."""
        risk_flags = []
        
        total_credits = bank_statement.get('total_credits', 0)
        total_debits = bank_statement.get('total_debits', 0)
        
        # Bank should show regular inflows from receivables
        if total_credits < receivables * 0.5:
            risk_flags.append("Bank credits lower than receivables - possible collection issues")
        
        # Check for seasonal patterns or irregularities
        if total_debits > total_credits * 1.2:
            risk_flags.append("High debit turnover - verify payment patterns")
        
        return {'risk_flags': risk_flags}
    
    def calculate_max_working_capital_loan(
        self,
        fin_data: Dict[str, float],
        industry: str = 'manufacturing'
    ) -> Dict[str, Any]:
        """
        Calculate maximum working capital loan eligibility.
        
        Method: Based on 25% of annual turnover (as per RBI guidelines for WC loans)
        Or: Based on working capital gap analysis
        """
        revenue = fin_data.get('revenue', 0)
        
        # Method 1: Turnover-based (RBI guidelines - 25% of annual turnover)
        max_by_turnover = revenue * 0.25
        
        # Method 2: Based on working capital gap
        if self.analysis:
            wc_gap = self.analysis.working_capital_gap
            max_by_gap = max(0, wc_gap * 1.2)  # 20% buffer
        else:
            # Calculate approximate gap
            cogs = self._derive_cogs(fin_data)
            wc_req = self._derive_receivables(revenue) + self._derive_inventory(cogs) - self._derive_payables(cogs)
            max_by_gap = max(0, wc_req * 1.2)
        
        # Method 3: Based on current assets
        current_assets = fin_data.get('current_assets', fin_data.get('assets', 0) * 0.4)
        current_liabilities = fin_data.get('current_liabilities', fin_data.get('liabilities', 0) * 0.6)
        net_wc = current_assets - current_liabilities
        max_by_net_wc = max(0, net_wc * 2)  # 2x net WC
        
        # Take the minimum of all methods
        recommended_max = min(max_by_turnover, max_by_gap, max_by_net_wc)
        
        return {
            'max_by_turnover_25pct': max_by_turnover,
            'max_by_wc_gap': max_by_gap,
            'max_by_net_wc': max_by_net_wc,
            'recommended_max': recommended_max,
            'method_used': 'Minimum of turnover, WC gap, and net WC methods'
        }
    
    def generate_report(self) -> str:
        """Generate formatted working capital analysis report."""
        if not self.analysis:
            return "No analysis available."
        
        a = self.analysis
        lines = []
        
        lines.append("=" * 70)
        lines.append("WORKING CAPITAL ANALYSIS REPORT")
        lines.append("=" * 70)
        lines.append("")
        
        lines.append("-" * 70)
        lines.append("KEY METRICS")
        lines.append("-" * 70)
        lines.append(f"Operating Cycle: {a.operating_cycle_days:.1f} days")
        lines.append(f"Cash Conversion Cycle: {a.cash_conversion_cycle:.1f} days")
        lines.append(f"Current Ratio: {a.current_ratio:.2f}")
        lines.append(f"Quick Ratio: {a.quick_ratio:.2f}")
        lines.append(f"Working Capital Turnover: {a.working_capital_turnover:.2f}x")
        lines.append("")
        
        lines.append("-" * 70)
        lines.append("WORKING CAPITAL POSITION")
        lines.append("-" * 70)
        lines.append(f"Working Capital Requirement: ₹{a.working_capital_requirement:,.0f}")
        lines.append(f"Current Working Capital: ₹{a.current_working_capital:,.0f}")
        lines.append(f"Working Capital Gap: ₹{a.working_capital_gap:,.0f}")
        lines.append("")
        
        if a.analysis_summary:
            lines.append("-" * 70)
            lines.append("ANALYSIS SUMMARY")
            lines.append("-" * 70)
            for item in a.analysis_summary:
                lines.append(f"✓ {item}")
            lines.append("")
        
        if a.risk_flags:
            lines.append("-" * 70)
            lines.append("RISK FLAGS")
            lines.append("-" * 70)
            for flag in a.risk_flags:
                lines.append(f"⚠️ {flag}")
            lines.append("")
        
        lines.append("-" * 70)
        lines.append("RECOMMENDATION")
        lines.append("-" * 70)
        lines.append(a.recommendation)
        
        return "\n".join(lines)


def analyze_working_capital(**kwargs) -> WorkingCapitalAnalysis:
    """Convenience function for working capital analysis."""
    analyzer = WorkingCapitalAnalyzer()
    return analyzer.analyze(**kwargs)

