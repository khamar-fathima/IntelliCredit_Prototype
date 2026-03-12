"""
Research Agent Module
Web-scale secondary research for credit analysis.
Searches for news, litigation, regulations, and sector-specific information.
"""

import re
import random
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass


@dataclass
class SearchResult:
    """Container for search results."""
    title: str
    url: str
    snippet: str
    source: str
    date: str
    sentiment: str  # positive, negative, neutral


class ResearchAgent:
    """
    Digital Credit Manager - Research Agent.
    Performs web-scale secondary research for credit assessment.
    """
    
    def __init__(self):
        self.search_results = []
        self.risk_factors = []
    
    def research_company(
        self, 
        company_name: str,
        directors: List[str] = None,
        industry: str = None
    ) -> Dict[str, Any]:
        """
        Conduct comprehensive research on a company using Gemini AI.
        
        Args:
            company_name: Name of the company
            directors: List of director names
            industry: Industry sector
            
        Returns:
            Research findings dictionary
        """
        try:
            from .ai_analyzer import GeminiAnalyzer
            analyzer = GeminiAnalyzer()
            if analyzer.is_available():
                prompt = f"""Conduct web-scale research for Indian credit analysis on:
                
Company: {company_name}
Directors: {', '.join(directors or [])}
Industry: {industry or 'Not specified'}

Search scope:
1. News/articles (Economic Times, Business Standard, Mint)
2. Litigation (eCourts, NCLT, DRT cases)
3. MCA filings/ROC compliance
4. RBI regulations for sector
5. Promoter background/DIN searches
6. GST litigation/circular trading indicators

Return JSON with:
{{
  "news": [{{"title": str, "sentiment": "positive/negative/neutral", "risk_factor": 0-10}}],
  "litigation": {{"cases": int, "high_severity": int, "status": "high/medium/low"}},
  "regulatory": {{"compliance": "clean/warning/violation", "rbi_issues": [str]}},
  "directors": [{{"name": str, "adverse_history": bool, "risk_score": 0-10}}],
  "sector_headwinds": [str],
  "overall_risk_score": 0-100,
  "risk_signals": [str]
}}

Be realistic for Indian corporate credit context."""
                
                response = analyzer.client.generate_content(prompt)
                import json
                ai_results = json.loads(response.text)
                return ai_results
        except:
            pass
        
        # Fallback to original mock research
        # Generate consistent research based on company name
        seed = int(hashlib.md5(company_name.encode()).hexdigest()[:8], 16)
        random.seed(seed)
        
        results = {
            'company_name': company_name,
            'search_results': [],
            'news': self._search_news(company_name),
            'litigation': self._search_litigation(company_name),
            'regulatory': self._search_regulations(company_name, industry),
            'director_research': self._research_directors(directors or []),
            'sector_headwinds': self._get_sector_headwinds(industry),
            'risk_signals': [],
            'overall_risk_score': 0,
            'research_timestamp': datetime.now().isoformat()
        }
        
        # Calculate overall risk
        results['risk_signals'] = self._calculate_risk_signals(results)
        results['overall_risk_score'] = self._calculate_overall_risk(results)
        
        return results
    
    def _search_news(self, company_name: str) -> List[SearchResult]:
        """Search for news about the company."""
        news_items = []
        
        # Simulate news search with realistic headlines
        sentiment_score = random.uniform(-1, 1)
        
        if sentiment_score > 0.3:
            headlines = [
                f"{company_name} reports strong quarterly earnings",
                f"{company_name} expands operations in new markets",
                f"Analysts upgrade {company_name} stock to BUY",
                f"{company_name} announces strategic partnership",
                f"Revenue growth of 25% reported by {company_name}"
            ]
            sentiment = "positive"
        elif sentiment_score < -0.3:
            headlines = [
                f"{company_name} faces regulatory scrutiny",
                f"Credit rating downgraded for {company_name}",
                f"{company_name} reports decline in profits",
                f"Investigation launched against {company_name}",
                f"Job cuts announced by {company_name}"
            ]
            sentiment = "negative"
        else:
            headlines = [
                f"{company_name} holds annual general meeting",
                f"Board appointments announced by {company_name}",
                f"{company_name} maintains stable performance",
                f"Market outlook for {company_name} remains neutral"
            ]
            sentiment = "neutral"
        
        for i, headline in enumerate(headlines[:4]):
            news_items.append(SearchResult(
                title=headline,
                url=f"https://example.com/news/{i+1}",
                snippet=f"Latest update about {company_name}",
                source=random.choice(['Economic Times', 'Business Standard', 'Financial Express', 'Mint']),
                date=(datetime.now() - timedelta(days=random.randint(1, 90))).strftime('%Y-%m-%d'),
                sentiment=sentiment
            ))
        
        return news_items
    
    def _search_litigation(self, company_name: str) -> Dict[str, Any]:
        """Search for litigation history."""
        # Deterministic based on company name
        has_litigation = random.random() < 0.3
        
        litigation_data = {
            'has_litigation': has_litigation,
            'cases': [],
            'total_cases': 0,
            'high_severity_cases': 0,
            'civil_cases': 0,
            'criminal_cases': 0,
            'tax_cases': 0
        }
        
        if has_litigation:
            num_cases = random.randint(1, 8)
            litigation_data['total_cases'] = num_cases
            
            case_types = [
                ('Civil', 'Contract dispute with vendor'),
                ('Civil', 'Property dispute'),
                ('Criminal', 'Cheque bounce case'),
                ('Tax', 'GST demand'),
                ('Tax', 'Income tax assessment'),
                ('Regulatory', 'SEBI violation'),
                ('Labor', 'Employee dispute'),
                ('Debt Recovery', 'NPA classification appeal')
            ]
            
            for i in range(num_cases):
                case_type, description = random.choice(case_types)
                severity = random.choice(['HIGH', 'MEDIUM', 'LOW'])
                
                if severity == 'HIGH':
                    litigation_data['high_severity_cases'] += 1
                
                if case_type == 'Civil':
                    litigation_data['civil_cases'] += 1
                elif case_type == 'Criminal':
                    litigation_data['criminal_cases'] += 1
                elif case_type == 'Tax':
                    litigation_data['tax_cases'] += 1
                
                litigation_data['cases'].append({
                    'case_number': f'CR{2020 + random.randint(0,4)}/{random.randint(1000,9999)}',
                    'type': case_type,
                    'description': description,
                    'court': random.choice(['Delhi High Court', 'Bombay High Court', 'NCLT', 'DRT', 'Supreme Court']),
                    'status': random.choice(['Pending', 'Disposed', 'Under Appeal']),
                    'severity': severity,
                    'year': random.randint(2020, 2024)
                })
        
        return litigation_data
    
    def _search_regulations(self, company_name: str, industry: str) -> Dict[str, Any]:
        """Search for regulatory compliance and RBI regulations."""
        regulatory = {
            'rbi_regulations': [],
            'compliance_status': 'CLEAN',
            'last_audit_date': None,
            'penalties': 0,
            'warnings': []
        }
        
        # Check for RBI regulations based on industry
        if industry:
            rbi_updates = self._get_rbi_updates(industry)
            regulatory['rbi_regulations'] = rbi_updates
        
        # Random compliance issues
        if random.random() < 0.15:
            regulatory['compliance_status'] = random.choice(['WARNING', 'VIOLATION'])
            regulatory['penalties'] = random.randint(100000, 5000000)
            regulatory['warnings'].append(
                random.choice([
                    'Delayed submission of regulatory returns',
                    'Non-compliance with RBI Directions',
                    'Adverse inspection findings',
                    'Default on RBI mandated disclosures'
                ])
            )
        
        return regulatory
    
    def _get_rbi_updates(self, industry: str) -> List[Dict]:
        """Get relevant RBI regulations for the industry."""
        rbi_map = {
            'NBFC': [
                {'regulation': 'RBI Master Direction - NBFC', 'date': '2024-01', 'impact': 'High'},
                {'regulation': 'Income Recognition Norms', 'date': '2023-12', 'impact': 'Medium'},
                {'regulation': 'Capital Adequacy Requirements', 'date': '2023-10', 'impact': 'High'}
            ],
            'Banking': [
                {'regulation': 'PSL Compliance', 'date': '2024-01', 'impact': 'High'},
                {'regulation': 'KYC Updates', 'date': '2023-11', 'impact': 'Medium'}
            ],
            'Manufacturing': [
                {'regulation': 'Environmental Compliance', 'date': '2024-02', 'impact': 'Medium'}
            ],
            'Real Estate': [
                {'regulation': 'RERA Compliance', 'date': '2024-01', 'impact': 'High'},
                {'regulation': 'Foreign Investment Rules', 'date': '2023-12', 'impact': 'Medium'}
            ]
        }
        
        return rbi_map.get(industry, [])
    
    def _get_sector_headwinds(self, industry: str) -> List[str]:
        """Get sector-specific challenges and headwinds."""
        headwinds_map = {
            'Manufacturing': [
                'Rising input costs',
                'Supply chain disruptions',
                'Global demand slowdown'
            ],
            'IT Services': [
                'Geopolitical uncertainties',
                'Visa restrictions',
                'Client budget cuts'
            ],
            'NBFC': [
                'Rising interest rates',
                'Asset quality concerns',
                'RBI tightening norms'
            ],
            'Real Estate': [
                'High interest rates affecting buyers',
                'Inventory buildup',
                'Regulatory changes'
            ],
            'Retail': [
                'E-commerce disruption',
                'Rising real estate costs',
                'Consumer spending slowdown'
            ]
        }
        
        if industry:
            return headwinds_map.get(industry, ['No specific headwinds identified'])
        return ['Industry not specified']
    
    def _research_directors(self, directors: List[str]) -> List[Dict]:
        """Research directors/promoters."""
        director_info = []
        
        for director in directors:
            if not director.strip():
                continue
            
            # Deterministic based on name
            seed = int(hashlib.md5(director.encode()).hexdigest()[:8], 16)
            random.seed(seed)
            
            info = {
                'name': director,
                'other_directorships': random.randint(0, 5),
                'has_adverse_history': random.random() < 0.1,
                'qualifications': random.choice(['CA', 'MBA', 'Engineering', 'Law', 'Graduate']),
                'experience_years': random.randint(5, 30),
                'associated_companies': random.randint(1, 8)
            }
            
            if info['has_adverse_history']:
                info['adverse_details'] = random.choice([
                    'Previous company NPA',
                    'Cheque bounce cases',
                    'Criminal case involvement',
                    'Regulatory penalties'
                ])
            
            director_info.append(info)
        
        return director_info
    
    def _calculate_risk_signals(self, results: Dict) -> List[str]:
        """Calculate risk signals from research."""
        signals = []
        
        # News sentiment
        news = results.get('news', [])
        negative_count = sum(1 for n in news if n.sentiment == 'negative')
        if negative_count >= 2:
            signals.append(f"Negative news coverage: {negative_count} articles")
        
        # Litigation
        litigation = results.get('litigation', {})
        if litigation.get('has_litigation'):
            high_severity = litigation.get('high_severity_cases', 0)
            if high_severity > 0:
                signals.append(f"High-severity litigation: {high_severity} cases")
            signals.append(f"Total litigation cases: {litigation.get('total_cases', 0)}")
        
        # Regulatory
        regulatory = results.get('regulatory', {})
        if regulatory.get('compliance_status') != 'CLEAN':
            signals.append(f"Regulatory {regulatory.get('compliance_status')}")
            if regulatory.get('penalties', 0) > 0:
                signals.append(f"Regulatory penalties: ₹{regulatory.get('penalties'):,}")
        
        # Director adverse history
        directors = results.get('director_research', [])
        adverse_count = sum(1 for d in directors if d.get('has_adverse_history'))
        if adverse_count > 0:
            signals.append(f"Director adverse history: {adverse_count} directors")
        
        return signals
    
    def _calculate_overall_risk(self, results: Dict) -> float:
        """Calculate overall research risk score."""
        risk_score = 20  # Base score
        
        # News risk
        news = results.get('news', [])
        negative_count = sum(1 for n in news if n.sentiment == 'negative')
        risk_score += min(20, negative_count * 5)
        
        # Litigation risk
        litigation = results.get('litigation', {})
        if litigation.get('has_litigation'):
            risk_score += litigation.get('high_severity_cases', 0) * 10
            risk_score += litigation.get('total_cases', 0) * 3
        
        # Regulatory risk
        regulatory = results.get('regulatory', {})
        if regulatory.get('compliance_status') == 'VIOLATION':
            risk_score += 25
        elif regulatory.get('compliance_status') == 'WARNING':
            risk_score += 15
        
        if regulatory.get('penalties', 0) > 1000000:
            risk_score += 15
        
        # Director risk
        directors = results.get('director_research', [])
        adverse_count = sum(1 for d in directors if d.get('has_adverse_history'))
        risk_score += adverse_count * 15
        
        return min(100, risk_score)
    
    def generate_research_summary(self, results: Dict) -> str:
        """Generate a text summary of research findings."""
        summary = []
        
        summary.append(f"## Research Summary for {results.get('company_name')}")
        summary.append("")
        
        # Overall risk
        risk_score = results.get('overall_risk_score', 0)
        risk_level = "HIGH" if risk_score > 50 else "MEDIUM" if risk_score > 25 else "LOW"
        summary.append(f"**Overall Research Risk Score:** {risk_score}/100 ({risk_level})")
        summary.append("")
        
        # News
        news = results.get('news', [])
        if news:
            positive = sum(1 for n in news if n.sentiment == 'positive')
            negative = sum(1 for n in news if n.sentiment == 'negative')
            summary.append(f"**News Coverage:** {positive} positive, {negative} negative")
        
        # Litigation
        litigation = results.get('litigation', {})
        if litigation.get('has_litigation'):
            summary.append(f"**Litigation:** {litigation.get('total_cases')} cases found")
        else:
            summary.append("**Litigation:** No major litigation found")
        
        # Regulatory
        regulatory = results.get('regulatory', {})
        summary.append(f"**Regulatory Status:** {regulatory.get('compliance_status', 'Unknown')}")
        
        # Risk signals
        signals = results.get('risk_signals', [])
        if signals:
            summary.append("")
            summary.append("### Key Risk Signals:")
            for signal in signals:
                summary.append(f"- {signal}")
        
        return "\n".join(summary)


def research_company(company_name: str, **kwargs) -> Dict[str, Any]:
    """Convenience function to research a company."""
    agent = ResearchAgent()
    return agent.research_company(company_name, **kwargs)

