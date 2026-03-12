"""
Financial Data Ingestion Module
Extracts financial metrics from uploaded PDF documents or manual entry.
"""

import re
from typing import Dict, Optional, Any
from io import BytesIO


class FinancialDataExtractor:
    """Extracts financial metrics from PDF documents or manual entry."""
    
    # Regex patterns for common financial terms
    PATTERNS = {
        'revenue': r'(?:revenue|sales|turnover|total\s*income)[\s:]*[\₹$]?\s*([\d,]+(?:\.\d{2})?)',
        'profit': r'(?:net\s*profit|net\s*income|profit\s*after\s*tax)[\s:]*[\₹$]?\s*([\d,]+(?:\.\d{2})?)',
        'debt': r'(?:total\s*debt|borrowings|loans?|total\s*liabilities)[\s:]*[\₹$]?\s*([\d,]+(?:\.\d{2})?)',
        'equity': r'(?:shareholder|equity|net\s*worth|capital)[\s:]*[\₹$]?\s*([\d,]+(?:\.\d{2})?)',
        'assets': r'(?:total\s*assets|fixed\s*assets|current\s*assets)[\s:]*[\₹$]?\s*([\d,]+(?:\.\d{2})?)',
        'liabilities': r'(?:total\s*liabilities|current\s*liabilities)[\s:]*[\₹$]?\s*([\d,]+(?:\.\d{2})?)',
    }
    
    def __init__(self):
        self.extracted_data: Dict[str, float] = {}
    
    def extract_financials(self, file_data: Any = None, manual_data: Dict[str, float] = None, use_ai: bool = True) -> Dict[str, Any]:
        """
        Extract financial metrics + regulatory info + risks from PDF file or manual entry.
        
        Args:
            file_data: File object or bytes from uploaded PDF
            manual_data: Dictionary with manually entered financial values
            
        Returns:
            Dictionary containing extracted financial metrics + gstin/cin/risks
        """
        # If manual data is provided, use it directly
        if manual_data:
            result = self._process_manual_data(manual_data)
            result['gstin'] = None
            result['cin'] = None
            result['risks'] = []
            result['warnings'] = []
            result['company_name'] = 'Manual Entry'
            return result
        
        # If file data is provided, extract from file
        if file_data is not None:
            try:
                from .pdf_parser import EnhancedPDFParser
                parser = EnhancedPDFParser()
                
                # Basic extraction
                if hasattr(file_data, 'read'):
                    # Streamlit uploaded file - reset position
                    file_data.seek(0)
                    content = self._read_pdf_content(file_data)
                elif isinstance(file_data, bytes):
                    content = self._parse_pdf_bytes(file_data)
                else:
                    raise ValueError(f"Unsupported file data type: {type(file_data)}")
                
                # Use AI parsing if available
                if use_ai:
                    ai_extracted = self._gemini_parse_unstructured(content)
                    if ai_extracted:
                        fin_data = self._validate_and_defaults(ai_extracted)
                    else:
                        fin_data = self._validate_and_defaults(self._parse_financial_text(content))
                else:
                    fin_data = self._validate_and_defaults(self._parse_financial_text(content))
                
                # Enhanced parsing for regulatory info + risks
                file_data_copy = BytesIO(file_data.getvalue()) if hasattr(file_data, 'getvalue') else BytesIO(file_data)
                parse_result = parser.parse_financial_pdf(file_data_copy)
                
                # Extract company name from content
                company_match = re.search(r'(?:company|firm|limited|pvt|ltd)[:\s]*([A-Z][a-zA-Z\s&]{1,50})', content, re.IGNORECASE)
                company_name = company_match.group(1).strip() if company_match else 'Unknown Company'
                
                # Merge results (minimal changes - preserve all original logic)
                result = {
                    **fin_data,
                    'company_name': company_name,
                    'gstin': parse_result.get('extracted_metrics', {}).get('gstin'),
                    'cin': parse_result.get('extracted_metrics', {}).get('cin'),
                    'risks': parse_result.get('risks', []),
                    'warnings': parse_result.get('warnings', []),
                    'extraction_success': parse_result.get('extraction_success', True)
                }
                
                return result
                
            except ImportError:
                print("pdf_parser not available, falling back to basic extraction")
                # Original fallback logic preserved
                content = self._read_pdf_content(file_data) if hasattr(file_data, 'read') else "Sample text"
                regex_extracted = self._parse_financial_text(content)
                return self._validate_and_defaults(regex_extracted)
            except Exception as e:
                print(f"Error extracting financials from file: {e}")
                return self._get_default_financials()
        
        # No data provided, return defaults with metadata
        defaults = self._get_default_financials()
        defaults.update({
            'company_name': 'Demo Company',
            'gstin': None,
            'cin': None,
            'risks': [],
            'warnings': [],
            'extraction_success': False
        })
        return defaults
    
    def _process_manual_data(self, manual_data: Dict[str, float]) -> Dict[str, float]:
        """Process manually entered financial data."""
        data = {}
        
        # Map user-friendly names to internal keys
        key_mapping = {
            'revenue': 'revenue',
            'net_profit': 'profit',
            'profit': 'profit',
            'total_debt': 'debt',
            'debt': 'debt',
            'shareholder_equity': 'equity',
            'equity': 'equity',
            'total_assets': 'assets',
            'assets': 'assets',
            'total_liabilities': 'liabilities',
            'liabilities': 'liabilities',
        }
        
        for user_key, value in manual_data.items():
            internal_key = key_mapping.get(user_key, user_key)
            if value is not None and value != '':
                try:
                    data[internal_key] = float(value)
                except (ValueError, TypeError):
                    pass
        
        return self._validate_and_defaults(data)
    
    def _read_pdf_content(self, file_obj) -> str:
        """Read content from a file object."""
        try:
            import PyPDF2
            file_obj.seek(0)
            pdf_reader = PyPDF2.PdfReader(file_obj)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except ImportError:
            # Fallback: return sample text if PyPDF2 not available
            return self._get_sample_financial_text()
    
    def _parse_pdf_bytes(self, pdf_bytes: bytes) -> str:
        """Parse PDF from bytes."""
        try:
            import PyPDF2
            from io import BytesIO
            pdf_file = BytesIO(pdf_bytes)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text
        except ImportError:
            return self._get_sample_financial_text()
    
    def _parse_financial_text(self, text: str) -> Dict[str, float]:
        """Parse financial metrics from text using regex patterns."""
        results = {}
        text_lower = text.lower()
        
        for metric, pattern in self.PATTERNS.items():
            match = re.search(pattern, text_lower, re.IGNORECASE)
            if match:
                try:
                    value_str = match.group(1).replace(',', '')
                    results[metric] = float(value_str)
                except (ValueError, AttributeError):
                    pass
        
        return results
    
    def _validate_and_defaults(self, data: Dict[str, float]) -> Dict[str, float]:
        """Ensure all required fields have valid values."""
        defaults = self._get_default_financials()
        
        for key, default_value in defaults.items():
            if key not in data or data[key] <= 0:
                data[key] = default_value
        
        # Calculate derived metrics
        if data.get('equity', 0) > 0:
            data['debt_to_equity'] = data.get('debt', 0) / data['equity']
        else:
            data['debt_to_equity'] = 1.0
            
        if data.get('revenue', 0) > 0:
            data['profit_margin'] = (data.get('profit', 0) / data['revenue']) * 100
        else:
            data['profit_margin'] = 0.0
            
        # Calculate current ratio (liquidity)
        if data.get('liabilities', 0) > 0:
            data['current_ratio'] = data.get('assets', 0) / data['liabilities']
        else:
            data['current_ratio'] = 1.5
            
        # Calculate return on equity
        if data.get('equity', 0) > 0:
            data['roe'] = (data.get('profit', 0) / data['equity']) * 100
        else:
            data['roe'] = 0.0
            
        return data
    
    def _get_default_financials(self) -> Dict[str, float]:
        """Return default financial values when extraction fails."""
        return {
            'revenue': 10000000,
            'profit': 1500000,
            'debt': 3000000,
            'equity': 5000000,
            'assets': 12000000,
            'liabilities': 7000000,
            'debt_to_equity': 0.6,
            'profit_margin': 15.0,
            'current_ratio': 1.71,
            'roe': 30.0
        }
    
    def _gemini_parse_unstructured(self, text_content: str) -> Optional[Dict[str, float]]:
        """Use Gemini AI to parse unstructured financial documents."""
        try:
            from .ai_analyzer import GeminiAnalyzer
            analyzer = GeminiAnalyzer()
            if not analyzer.is_available():
                return None
            
            prompt = f"""Extract financial metrics from Indian annual report excerpt:

{text_content[:4000]}

Return ONLY JSON:
{{
  "revenue": 0,
  "profit": 0,
  "debt": 0,
  "equity": 0, 
  "assets": 0,
  "liabilities": 0
}}
Parse crore/lakh/crores format."""

            response = analyzer.client.generate_content(prompt)
            import json
            # Robust JSON parsing
            text = response.text.strip()
            if '```json' in text:
                text = text.split('```json')[1].split('```')[0]
            parsed = json.loads(text)
            return parsed
        except:
            return None
    
    def _get_sample_financial_text(self) -> str:
        """Return sample financial text for testing."""
        return """
        Financial Statement - Sample Company Ltd
        Revenue: 10,000,000
        Net Profit: 1,500,000
        Total Debt: 3,000,000
        Shareholder Equity: 5,000,000
        Total Assets: 12,000,000
        Total Liabilities: 7,000,000
        """


def extract_financials(file_data: Any = None, manual_data: Dict[str, float] = None, use_ai: bool = True) -> Dict[str, Any]:
    """
    Convenience function to extract financial data from a file or manual entry.
    
    Args:
        file_data: Uploaded file object or bytes
        manual_data: Dictionary of manually entered financial metrics
        
    Returns:
        Dictionary of financial metrics + regulatory info + risks
    """
    extractor = FinancialDataExtractor()
    return extractor.extract_financials(file_data, manual_data)

