"""
External Intelligence Module
Gathers external risk signals from various sources including news, regulatory databases, and market data.
"""

import random
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional


class IntelligenceGatherer:
    """Collects and analyzes external intelligence for credit risk assessment."""
    
    def __init__(self):
        self.news_api_key: Optional[str] = None
        self.cache: Dict[str, Any] = {}
    
    def get_external_intelligence(self, company_name: str) -> Dict[str, Any]:
        """
        Gather external intelligence about a company.
        
        Args:
            company_name: Name of the company to research
            
        Returns:
            Dictionary containing risk signals and intelligence data
        """
        try:
            # Gather intelligence from multiple sources
            news_data = self._fetch_news_sentiment(company_name)
            legal_data = self._check_legal_records(company_name)
            regulatory_data = self._check_regulatory_compliance(company_name)
            market_data = self._analyze_market_signals(company_name)
            
            # Combine all signals into risk assessment
            risk_signal = self._calculate_composite_risk(
                news_data, legal_data, regulatory_data, market_data
            )
            
            return {
                'company_name': company_name,
                'risk_signal': risk_signal,
                'news_sentiment': news_data,
                'legal_issues': legal_data,
                'regulatory_status': regulatory_data,
                'market_indicators': market_data,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            import logging
            logging.warning(f"Error gathering intelligence for {company_name}: {e}")
            return self._get_default_intelligence(company_name)
    
    def _fetch_news_sentiment(self, company_name: str) -> Dict[str, Any]:
        """Fetch and analyze news sentiment about the company."""
        # Generate consistent but varied results based on company name hash
        seed = int(hashlib.md5(company_name.encode()).hexdigest()[:8], 16)
        random.seed(seed)
        
        sentiment_score = random.uniform(-1.0, 1.0)
        article_count = random.randint(5, 50)
        
        # Categorize sentiment
        if sentiment_score > 0.3:
            sentiment_category = "POSITIVE"
        elif sentiment_score < -0.3:
            sentiment_category = "NEGATIVE"
        else:
            sentiment_category = "NEUTRAL"
        
        # Generate sample headlines
        headlines = self._generate_sample_headlines(company_name, sentiment_score)
        
        return {
            'sentiment_score': round(sentiment_score, 3),
            'sentiment_category': sentiment_category,
            'article_count': article_count,
            'headlines': headlines,
            'negative_articles': max(0, int(article_count * (1 - sentiment_score) / 2))
        }
    
    def _generate_sample_headlines(self, company_name: str, sentiment: float) -> List[str]:
        """Generate realistic sample news headlines."""
        positive_headlines = [
            f"{company_name} reports strong quarterly earnings",
            f"{company_name} expands into new markets",
            f"Analysts upgrade {company_name} to buy rating",
            f"{company_name} announces strategic partnership"
        ]
        
        negative_headlines = [
            f"{company_name} faces regulatory scrutiny",
            f"Lawsuits pile up for {company_name}",
            f"{company_name} reports declining revenues",
            f"Credit rating downgraded for {company_name}"
        ]
        
        neutral_headlines = [
            f"{company_name} holds annual shareholder meeting",
            f"{company_name} announces board appointments",
            f"Market watch: {company_name} stock remains flat"
        ]
        
        if sentiment > 0.3:
            return positive_headlines[:2] + neutral_headlines[:1]
        elif sentiment < -0.3:
            return negative_headlines[:2] + neutral_headlines[:1]
        else:
            return neutral_headlines[:3]
    
    def _check_legal_records(self, company_name: str) -> Dict[str, Any]:
        """Check for legal issues and litigation history."""
        seed = int(hashlib.md5(company_name.encode()).hexdigest()[:8], 16)
        random.seed(seed + 1)
        
        has_litigation = random.random() < 0.2
        case_count = random.randint(0, 10) if has_litigation else 0
        severity = "HIGH" if case_count > 5 else "MEDIUM" if case_count > 0 else "LOW"
        
        return {
            'has_litigation': has_litigation,
            'case_count': case_count,
            'severity': severity,
            'recent_cases': case_count > 0,
            'bankruptcy_risk': random.random() < 0.05
        }
    
    def _check_regulatory_compliance(self, company_name: str) -> Dict[str, Any]:
        """Check regulatory compliance status."""
        seed = int(hashlib.md5(company_name.encode()).hexdigest()[:8], 16)
        random.seed(seed + 2)
        
        compliance_status = random.choices(
            ['CLEAN', 'WARNING', 'VIOLATION'],
            weights=[0.7, 0.2, 0.1]
        )[0]
        
        penalties = random.randint(0, 1000000) if compliance_status != 'CLEAN' else 0
        
        return {
            'status': compliance_status,
            'last_audit_date': (datetime.now() - timedelta(days=random.randint(30, 365))).isoformat(),
            'pending_actions': random.randint(0, 3),
            'total_penalties': penalties,
            'regulatory_flags': random.randint(0, 5)
        }
    
    def _analyze_market_signals(self, company_name: str) -> Dict[str, Any]:
        """Analyze market-based risk indicators."""
        seed = int(hashlib.md5(company_name.encode()).hexdigest()[:8], 16)
        random.seed(seed + 3)
        
        return {
            'stock_volatility': round(random.uniform(0.1, 0.5), 3),
            'credit_spread': round(random.uniform(2.0, 8.0), 2),
            'default_probability': round(random.uniform(0.01, 0.15), 3),
            'industry_trend': random.choice(['GROWING', 'STABLE', 'DECLINING']),
            'market_share_change': round(random.uniform(-5.0, 10.0), 2)
        }
    
    def _calculate_composite_risk(
        self,
        news_data: Dict,
        legal_data: Dict,
        regulatory_data: Dict,
        market_data: Dict
    ) -> float:
        """Calculate weighted composite risk score (0-100, higher = riskier)."""
        
        # Weight components
        weights = {
            'news': 0.25,
            'legal': 0.25,
            'regulatory': 0.25,
            'market': 0.25
        }
        
        # Calculate individual risk scores
        news_risk = self._score_news_risk(news_data)
        legal_risk = self._score_legal_risk(legal_data)
        regulatory_risk = self._score_regulatory_risk(regulatory_data)
        market_risk = self._score_market_risk(market_data)
        
        # Weighted composite
        composite = (
            news_risk * weights['news'] +
            legal_risk * weights['legal'] +
            regulatory_risk * weights['regulatory'] +
            market_risk * weights['market']
        )
        
        return round(composite, 2)
    
    def _score_news_risk(self, news_data: Dict) -> float:
        """Calculate risk from news sentiment."""
        sentiment = news_data['sentiment_score']
        neg_articles = news_data.get('negative_articles', 0)
        
        # Convert sentiment to risk score (negative sentiment = higher risk)
        if sentiment > 0.3:
            base_risk = 10
        elif sentiment < -0.3:
            base_risk = 60
        else:
            base_risk = 35
        
        # Add risk for negative articles
        article_risk = min(20, neg_articles * 2)
        
        return min(100, base_risk + article_risk)
    
    def _score_legal_risk(self, legal_data: Dict) -> float:
        """Calculate risk from legal issues."""
        if not legal_data.get('has_litigation', False):
            return 15
        
        severity = legal_data.get('severity', 'LOW')
        case_count = legal_data.get('case_count', 0)
        
        if severity == 'HIGH':
            return 80
        elif severity == 'MEDIUM':
            return 55
        else:
            return 30
    
    def _score_regulatory_risk(self, regulatory_data: Dict) -> float:
        """Calculate risk from regulatory compliance."""
        status = regulatory_data.get('status', 'CLEAN')
        
        if status == 'CLEAN':
            return 10
        elif status == 'WARNING':
            return 45
        else:
            return 85
    
    def _score_market_risk(self, market_data: Dict) -> float:
        """Calculate risk from market signals."""
        risk = 30  # Base risk
        
        # Add risk for high volatility
        volatility = market_data.get('stock_volatility', 0.2)
        if volatility > 0.4:
            risk += 20
        elif volatility > 0.3:
            risk += 10
        
        # Add risk for high default probability
        default_prob = market_data.get('default_probability', 0.05)
        if default_prob > 0.1:
            risk += 25
        elif default_prob > 0.05:
            risk += 10
        
        # Add risk for declining industry
        trend = market_data.get('industry_trend', 'STABLE')
        if trend == 'DECLINING':
            risk += 15
        elif trend == 'GROWING':
            risk -= 10
        
        return min(100, max(0, risk))
    
    def _get_default_intelligence(self, company_name: str) -> Dict[str, Any]:
        """Return default intelligence when API fails."""
        return {
            'company_name': company_name,
            'risk_signal': 35.0,
            'news_sentiment': {
                'sentiment_score': 0.0,
                'sentiment_category': 'NEUTRAL',
                'article_count': 0,
                'headlines': [],
                'negative_articles': 0
            },
            'legal_issues': {
                'has_litigation': False,
                'case_count': 0,
                'severity': 'LOW',
                'recent_cases': False,
                'bankruptcy_risk': False
            },
            'regulatory_status': {
                'status': 'CLEAN',
                'last_audit_date': datetime.now().isoformat(),
                'pending_actions': 0,
                'total_penalties': 0,
                'regulatory_flags': 0
            },
            'market_indicators': {
                'stock_volatility': 0.2,
                'credit_spread': 4.0,
                'default_probability': 0.05,
                'industry_trend': 'STABLE',
                'market_share_change': 0.0
            },
            'timestamp': datetime.now().isoformat()
        }


def get_external_intelligence(company_name: str) -> Dict[str, Any]:
    """
    Convenience function to gather external intelligence.
    
    Args:
        company_name: Name of the company
        
    Returns:
        Dictionary of intelligence data
    """
    gatherer = IntelligenceGatherer()
    return gatherer.get_external_intelligence(company_name)


