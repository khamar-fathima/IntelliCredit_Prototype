"""
Enhanced PDF Parser Module
Advanced PDF parsing for financial documents, legal notices, and sanction letters.
Supports Indian context - GST, CIBIL, regulatory formats.
"""

import re
import io
from typing import Dict, Any, List, Optional
from datetime import datetime

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False


class EnhancedPDFParser:
    """Advanced PDF parser for credit appraisal documents."""
    
    # Financial keywords to search for
    FINANCIAL_PATTERNS = {
        'revenue': r'(?:total\s+)?revenue|sales|turnover|gross\s+income',
        'profit': r'net\s+profit|profit\s+after\s+tax|pat|nett?\s+profit',
        'debt': r'(?:total\s+)?debt|borrowings?|loans?\s+payable|liabilities',
        'equity': r'shareholders?\s+equity|net\s+worth|capital\s+reserves',
        'assets': r'(?:total\s+)?assets|fixed\s+assets|current\s+assets',
        'liabilities': r'(?:total\s+)?liabilities|current\s+liabilities',
        'ebitda': r'ebitda|earnings\s+before\s+interest',
        'interest': r'interest\s+(?:expense|paid)|finance\s+costs?'
    }
    
    # Indian regulatory patterns
    INDIAN_PATTERNS = {
        'gstin': r'[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}[Z]{1}[0-9A-Z]{1}',
        'cin': r'[U|L][0-9]{5}[A-Z]{2}[0-9]{4}[A-Z]{3}[0-9]{6}',
        'tan': r'[A-Z]{4}[0-9]{5}[A-Z]{1}',
        'pan': r'[A-Z]{5}[0-9]{4}[A-Z]{1}'
    }
    
    def __init__(self):
        self.extracted_data = {}
        self.risks = []
        self.warnings = []
    
    def parse_financial_pdf(self, file_data) -> Dict[str, Any]:
        """
        Parse financial statements from PDF.
        
        Args:
            file_data: Uploaded PDF file or file path
            
        Returns:
            Dictionary containing extracted financial data
        """
        if not PYMUPDF_AVAILABLE:
            return self._get_fallback_data()
        
        try:
            # Handle Streamlit uploaded file
            if hasattr(file_data, 'read'):
                file_data.seek(0)
                pdf_doc = fitz.open(stream=file_data.read(), filetype="pdf")
            else:
                pdf_doc = fitz.open(file_data)
            
            full_text = ""
            tables = []
            
            # Extract text from all pages
            for page_num in range(len(pdf_doc)):
                page = pdf_doc[page_num]
                full_text += page.get_text()
                
                # Try to extract tables
                try:
                    tables.extend(page.extract_tables())
                except:
                    pass
            
            pdf_doc.close()
            
            # Parse the extracted text
            self.extracted_data = self._extract_financial_metrics(full_text, tables)
            
            # Check for red flags
            self._analyze_red_flags(full_text)
            
            return {
                'extracted_metrics': self.extracted_data,
                'risks': self.risks,
                'warnings': self.warnings,
                'raw_text_length': len(full_text),
                'pages': len(pdf_doc) if hasattr(pdf_doc, '__len__') else 0,
                'extraction_success': True
            }
            
        except Exception as e:
            print(f"PDF parsing error: {e}")
            return self._get_fallback_data()
    
    def _extract_financial_metrics(self, text: str, tables: List) -> Dict[str, Any]:
        """Extract financial metrics using regex patterns."""
        metrics = {}
        text_lower = text.lower()
        
        for metric_name, pattern in self.FINANCIAL_PATTERNS.items():
            # Try to find the metric value
            matches = re.findall(
                f'{pattern}[^\\n]{{0,50}}?([0-9,]+(?:\\.[0-9]+)?)',
                text_lower
            )
            
            if matches:
                # Get the most likely value (usually the largest number)
                values = [float(m.replace(',', '')) for m in matches]
                max_value = max(values) if values else 0
                metrics[metric_name] = max_value
        
        # Try to extract year/period
        year_match = re.search(r'(?:fy|fiscal\s*year)[\\s-]*([0-9]{2,4})', text_lower)
        if year_match:
            metrics['fiscal_year'] = year_match.group(1)
        
        # Extract GSTIN if present
        gstin_match = re.search(self.INDIAN_PATTERNS['gstin'], text.upper())
        if gstin_match:
            metrics['gstin'] = gstin_match.group(0)
        
        # Extract CIN if present
        cin_match = re.search(self.INDIAN_PATTERNS['cin'], text.upper())
        if cin_match:
            metrics['cin'] = cin_match.group(0)
        
        return metrics
    
    def _analyze_red_flags(self, text: str):
        """Analyze text for red flags and warnings."""
        text_lower = text.lower()
        
        # High-risk keywords
        red_flag_keywords = [
            'default', 'npa', 'non-performing', 'suit filed', ' litigation',
            'insolvency', 'bankruptcy', 'winding up', 'liquidate',
            'fraud', 'investigation', ' raided', 'penalty', 'fine'
        ]
        
        # Warning keywords
        warning_keywords = [
            'contingent liability', 'disclaimer', 'qualified opinion',
            'going concern', 'material uncertainty', 'restructure',
            'restated', 'adjusted', 'penal interest'
        ]
        
        for keyword in red_flag_keywords:
            if keyword in text_lower:
                self.risks.append(f"Red flag detected: {keyword.title()}")
        
        for keyword in warning_keywords:
            if keyword in text_lower:
                self.warnings.append(f"Warning: {keyword.title()} mentioned")
    
    def parse_sanction_letter(self, file_data) -> Dict[str, Any]:
        """
        Parse loan sanction letter to extract terms.
        
        Args:
            file_data: Uploaded PDF file
            
        Returns:
            Dictionary containing loan terms
        """
        if not PYMUPDF_AVAILABLE:
            return {}
        
        try:
            if hasattr(file_data, 'read'):
                file_data.seek(0)
                pdf_doc = fitz.open(stream=file_data.read(), filetype="pdf")
            else:
                pdf_doc = fitz.open(file_data)
            
            text = ""
            for page in pdf_doc:
                text += page.get_text()
            pdf_doc.close()
            
            # Extract loan terms
            terms = {}
            
            # Sanctioned amount
            amount_match = re.search(
                r'sanction(?:ed)?\s+(?:amount|loan|credit)[:\s]+(?:rs\.?|₹|inr)?\s*([0-9,]+)',
                text, re.IGNORECASE
            )
            if amount_match:
                terms['sanctioned_amount'] = float(amount_match.group(1).replace(',', ''))
            
            # Interest rate
            rate_match = re.search(
                r'(?:interest\s+)?rate[:\s]+(?:@)?\s*([0-9.]+)\s*%',
                text, re.IGNORECASE
            )
            if rate_match:
                terms['interest_rate'] = float(rate_match.group(1))
            
            # Tenure
            tenure_match = re.search(
                r'tenure[:\s]+([0-9]+)\s*(?:months?|years?)',
                text, re.IGNORECASE
            )
            if tenure_match:
                terms['tenure_months'] = int(tenure_match.group(1))
            
            # Security/Collateral
            security_match = re.search(
                r'security[:\s]+([^\n]+)',
                text, re.IGNORECASE
            )
            if security_match:
                terms['security'] = security_match.group(1).strip()
            
            return terms
            
        except Exception as e:
            print(f"Sanction letter parsing error: {e}")
            return {}
    
    def validate_gst_against_bank(
        self, 
        gst_data: Dict, 
        bank_statement: Dict
    ) -> Dict[str, Any]:
        """
        Cross-validate GST returns against bank statement.
        Identifies potential circular trading or revenue inflation.
        
        Args:
            gst_data: GST return data (sales, purchases, etc.)
            bank_statement: Bank statement data (credits, debits)
            
        Returns:
            Validation results with flags
        """
        results = {
            'is_valid': True,
            'flags': [],
            'warnings': [],
            'risk_score': 0
        }
        
        try:
            gst_sales = gst_data.get('sales', 0)
            bank_credits = bank_statement.get('total_credits', 0)
            
            # Check if bank credits are significantly higher than GST sales
            # (could indicate circular trading)
            if bank_credits > 0 and gst_sales > 0:
                ratio = bank_credits / gst_sales
                
                if ratio > 1.5:
                    results['flags'].append(
                        f"Bank credits ({ratio:.1f}x) significantly exceed GST sales - potential circular trading"
                    )
                    results['risk_score'] += 30
                    results['is_valid'] = False
                elif ratio > 1.2:
                    results['warnings'].append(
                        "Bank credits moderately exceed GST sales - verify business nature"
                    )
                    results['risk_score'] += 15
            
            # Check for round-trip transactions
            round_trips = self._detect_round_trips(bank_statement)
            if round_trips > 0:
                results['flags'].append(
                    f"Detected {round_trips} potential round-trip transactions"
                )
                results['risk_score'] += 25
            
            # Low cash deposits vs reported income
            cash_deposits = bank_statement.get('cash_deposits', 0)
            if cash_deposits > 0 and gst_sales > 0:
                cash_ratio = cash_deposits / gst_sales
                if cash_ratio < 0.05:
                    results['warnings'].append(
                        "Low cash deposits relative to GST sales - verify cash handling"
                    )
                    results['risk_score'] += 10
            
        except Exception as e:
            print(f"GST validation error: {e}")
        
        return results
    
    def _detect_round_trips(self, bank_statement: Dict) -> int:
        """Detect potential round-trip transactions."""
        transactions = bank_statement.get('transactions', [])
        round_trips = 0
        
        # Look for similar amounts going in and out
        for i, tx in enumerate(transactions):
            amount = tx.get('amount', 0)
            if amount > 0:
                # Look for similar amount in opposite direction
                for j, tx2 in enumerate(transactions):
                    if i != j and abs(tx2.get('amount', 0) + amount) < 100:
                        # Within 100 rupees
                        if tx.get('date') == tx2.get('date'):
                            round_trips += 1
                            break
        
        return round_trips
    
    def _get_fallback_data(self) -> Dict[str, Any]:
        """Return fallback data when PDF parsing fails."""
        return {
            'extracted_metrics': {},
            'risks': ['PDF parsing not available'],
            'warnings': [],
            'extraction_success': False
        }


def parse_document(file_data, doc_type: str = 'financial') -> Dict[str, Any]:
    """
    Convenience function to parse documents.
    
    Args:
        file_data: Uploaded file
        doc_type: Type of document ('financial', 'sanction', 'legal')
        
    Returns:
        Parsed data dictionary
    """
    parser = EnhancedPDFParser()
    
    if doc_type == 'financial':
        return parser.parse_financial_pdf(file_data)
    elif doc_type == 'sanction':
        return parser.parse_sanction_letter(file_data)
    else:
        return parser.parse_financial_pdf(file_data)

