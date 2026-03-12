"""
BACKUP of original complex app/ui.py - IntelliCredit Single-Page Complex UI
(Kept as backup - task restored tab-based UI to app/ui.py)
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import all required modules
from models import ingestion, research, scorer, fraud_radar, ai_analyzer, cam_generator
from models.five_cs import FiveCsScorer, assess_five_cs
from models.recommendation_engine import RecommendationEngine, get_recommendation

# Import new Indian context modules
try:
    from models.gst_validator import GSTValidator, validate_gst_returns
    GST_VALIDATOR_AVAILABLE = True
except ImportError:
    GST_VALIDATOR_AVAILABLE = False
    st.info("GST Validator module ready (uses mock data for demo)")

try:
    from models.cibil_integration import CIBILIntegration, fetch_cibil_report
    CIBIL_AVAILABLE = True
except ImportError:
    CIBIL_AVAILABLE = False
    st.info("CIBIL module ready (uses mock data for demo)")

try:
    from models.working_capital import WorkingCapitalAnalyzer, analyze_working_capital
    WORKING_CAPITAL_AVAILABLE = True
except ImportError:
    WORKING_CAPITAL_AVAILABLE = False
    st.info("Working Capital module ready (uses mock data for demo)")

# Page configuration
st.set_page_config(
    page_title="IntelliCredit - AI Credit Decisioning",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

def _coalesce_number(value, default: float) -> float:
    """Return a safe float for Streamlit numeric widgets."""
    if value is None:
        return float(default)
    try:
        return float(value)
    except (TypeError, ValueError):
        return float(default)


def _safe_option_index(options, value, fallback_value):
    """Resolve Streamlit selectbox index from a session value."""
    if value in options:
        return options.index(value)
    if fallback_value in options:
        return options.index(fallback_value)
    return 0


def _hydrate_session_from_fin_data(fin_data: dict | None, *, force: bool = False) -> None:
    """
    Populate UI session_state keys from extracted `fin_data`.
    This must run BEFORE widgets are created to auto-fill fields.
    """
    if not fin_data:
        return

    # Core financials
    if force or 'ui_revenue' not in st.session_state:
        st.session_state.ui_revenue = _coalesce_number(fin_data.get('revenue'), 10000000.0)
    if force or 'ui_profit' not in st.session_state:
        st.session_state.ui_profit = _coalesce_number(fin_data.get('profit'), 1500000.0)
    if force or 'ui_debt' not in st.session_state:
        st.session_state.ui_debt = _coalesce_number(fin_data.get('debt'), 3000000.0)
    if force or 'ui_equity' not in st.session_state:
        st.session_state.ui_equity = _coalesce_number(fin_data.get('equity'), 5000000.0)
    if force or 'ui_assets' not in st.session_state:
        st.session_state.ui_assets = _coalesce_number(fin_data.get('assets'), 12000000.0)
    if force or 'ui_liabilities' not in st.session_state:
        st.session_state.ui_liabilities = _coalesce_number(fin_data.get('liabilities'), 7000000.0)

    # Company identifiers (for CIBIL/GST pages)
    extracted_company = fin_data.get('company_name')
    if extracted_company and (force or 'ui_company_name' not in st.session_state):
        st.session_state.ui_company_name = str(extracted_company)
    extracted_cin = fin_data.get('cin')
    if extracted_cin and (force or 'ui_cin' not in st.session_state):
        st.session_state.ui_cin = str(extracted_cin)
    extracted_gstin = fin_data.get('gstin')
    if extracted_gstin and (force or 'ui_gstin' not in st.session_state):
        st.session_state.ui_gstin = str(extracted_gstin)


def _init_credit_analysis_ui_state() -> None:
    """
    Ensure session_state contains defaults for Credit Analysis widgets,
    seeded from `fin_data` when available.
    """
    _hydrate_session_from_fin_data(st.session_state.get('fin_data'), force=False)

    # Financial defaults (manual entry form)
    st.session_state.setdefault('ui_revenue', 10000000.0)
    st.session_state.setdefault('ui_profit', 1500000.0)
    st.session_state.setdefault('ui_debt', 3000000.0)
    st.session_state.setdefault('ui_equity', 5000000.0)
    st.session_state.setdefault('ui_assets', 12000000.0)
    st.session_state.setdefault('ui_liabilities', 7000000.0)

    # Company profile defaults
    st.session_state.setdefault('ui_company_name', "Global Exports Pvt Ltd")
    st.session_state.setdefault('ui_industry', "Manufacturing")
    st.session_state.setdefault('ui_years_in_business', 10)
    st.session_state.setdefault('ui_employees', 50)
    st.session_state.setdefault('ui_business_type', "Private Limited")
    st.session_state.setdefault('ui_geographic_presence', "Pan India")

    # Loan proposal defaults
    st.session_state.setdefault('ui_loan_amount', 5000000.0)
    st.session_state.setdefault('ui_loan_purpose', "Working Capital")
    st.session_state.setdefault('ui_loan_tenure', 36)
    st.session_state.setdefault('ui_collateral_type', "Property")
    st.session_state.setdefault('ui_interest_rate', 12.0)

    # Credit history defaults
    st.session_state.setdefault('ui_has_previous_loans', True)
    st.session_state.setdefault('ui_has_defaults', False)
    st.session_state.setdefault('ui_tax_compliance', "Compliant")


def main():
    """Main application entry point."""
    
    # Header
    st.title("🏦 IntelliCredit")
    st.subheader("AI-Powered Credit Decisioning Engine for Indian Corporate Lending")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Go to",
        ["Credit Analysis", "Five Cs Assessment", "Research Agent", "GST Validation", "CIBIL Report", "Working Capital", "CAM Generator", "Settings"]
    )
    
    if page == "Credit Analysis":
        credit_analysis_page()
    elif page == "Five Cs Assessment":
        five_cs_page()
    elif page == "Research Agent":
        research_agent_page()
    elif page == "GST Validation":
        gst_validation_page()
    elif page == "CIBIL Report":
        cibil_page()
    elif page == "Working Capital":
        working_capital_page()
    elif page == "CAM Generator":
        cam_generator_page()
    else:
        settings_page()


def credit_analysis_page():
    """Main credit analysis page."""
    st.header("📊 Credit Analysis")
    st.markdown("Upload financial documents and analyze creditworthiness")

    # Must run before any widgets to allow auto-fill.
    _init_credit_analysis_ui_state()
    
    # Create tabs for different input methods
    tab1, tab2 = st.tabs(["📄 Upload Documents", "✏️ Manual Entry"])
    
    with tab1:
        st.subheader("Upload Financial Documents")
        uploaded_file = st.file_uploader(
            "Upload Annual Report / Financial Statement (PDF)",
            type=["pdf"],
            help="Upload PDF files containing financial statements"
        )
        
        if uploaded_file:
            with st.spinner("Extracting financial data..."):
                try:
                    # Extract financials from PDF
                    fin_data = ingestion.extract_financials(uploaded_file)
                    st.success("Financial data extracted successfully!")

                    # Persist extracted data and hydrate UI defaults
                    st.session_state['fin_data'] = fin_data
                    _hydrate_session_from_fin_data(fin_data, force=True)
                    
                    # Display extracted data
                    st.subheader("Extracted Financial Data")
                    display_financial_data(fin_data)
                except Exception as e:
                    st.error(f"Error extracting data: {str(e)}")
    
    with tab2:
        st.subheader("Manual Financial Entry")
        
        # Create form for manual entry
        with st.form("manual_entry_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                revenue = st.number_input(
                    "Revenue (₹)", min_value=0.0, value=float(st.session_state.ui_revenue),
                    step=100000.0, key="ui_revenue"
                )
                profit = st.number_input(
                    "Net Profit (₹)", min_value=0.0, value=float(st.session_state.ui_profit),
                    step=100000.0, key="ui_profit"
                )
                debt = st.number_input(
                    "Total Debt (₹)", min_value=0.0, value=float(st.session_state.ui_debt),
                    step=100000.0, key="ui_debt"
                )
            
            with col2:
                equity = st.number_input(
                    "Shareholder Equity (₹)", min_value=0.0, value=float(st.session_state.ui_equity),
                    step=100000.0, key="ui_equity"
                )
                assets = st.number_input(
                    "Total Assets (₹)", min_value=0.0, value=float(st.session_state.ui_assets),
                    step=100000.0, key="ui_assets"
                )
                liabilities = st.number_input(
                    "Total Liabilities (₹)", min_value=0.0, value=float(st.session_state.ui_liabilities),
                    step=100000.0, key="ui_liabilities"
                )
            
            submit_button = st.form_submit_button("Analyze Credit")
            
            if submit_button:
                manual_data = {
                    'revenue': revenue,
                    'profit': profit,
                    'debt': debt,
                    'equity': equity,
                    'assets': assets,
                    'liabilities': liabilities
                }
                fin_data = ingestion.extract_financials(manual_data=manual_data)
                st.session_state['fin_data'] = fin_data
                _hydrate_session_from_fin_data(fin_data, force=True)
    
    # Company Information Section
    st.divider()
    st.subheader("🏢 Company Information")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        company_name = st.text_input("Company Name", value=st.session_state.ui_company_name, key="ui_company_name")

        industry_options = [
            "Manufacturing", "IT Services", "Healthcare", "Retail", "Construction",
            "Textile", "Chemicals", "Pharmaceuticals", "Automobile", "Other"
        ]
        industry = st.selectbox(
            "Industry",
            industry_options,
            index=_safe_option_index(industry_options, st.session_state.ui_industry, "Manufacturing"),
            key="ui_industry"
        )
    
    with col2:
        years_in_business = st.number_input(
            "Years in Business", min_value=0, value=int(st.session_state.ui_years_in_business), key="ui_years_in_business"
        )
        employees = st.number_input(
            "Number of Employees", min_value=0, value=int(st.session_state.ui_employees), key="ui_employees"
        )
    
    with col3:
        business_type_options = ["Private Limited", "Public Limited", "LLP", "Partnership", "Sole Proprietorship"]
        business_type = st.selectbox(
            "Business Type",
            business_type_options,
            index=_safe_option_index(business_type_options, st.session_state.ui_business_type, "Private Limited"),
            key="ui_business_type"
        )
        geo_options = ["Pan India", "Regional", "State Level", "International"]
        geographic_presence = st.selectbox(
            "Geographic Presence",
            geo_options,
            index=_safe_option_index(geo_options, st.session_state.ui_geographic_presence, "Pan India"),
            key="ui_geographic_presence"
        )
    
    business_profile = {
        'industry': industry.lower().replace(" ", "_"),
        'business_type': business_type,
        'years_in_business': years_in_business,
        'employees': employees,
        'geographic_presence': geographic_presence
    }
    
    # Loan Details Section
    st.divider()
    st.subheader("💰 Loan Proposal")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        loan_amount = st.number_input(
            "Requested Loan Amount (₹)", min_value=0.0, value=float(st.session_state.ui_loan_amount),
            step=100000.0, key="ui_loan_amount"
        )
        loan_purpose_options = [
            "Working Capital", "Machine/Equipment Purchase", "Business Expansion",
            "Inventory Funding", "Debt Refinancing", "Real Estate Purchase", "Other"
        ]
        loan_purpose = st.selectbox(
            "Loan Purpose",
            loan_purpose_options,
            index=_safe_option_index(loan_purpose_options, st.session_state.ui_loan_purpose, "Working Capital"),
            key="ui_loan_purpose"
        )
    
    with col2:
        loan_tenure = st.number_input(
            "Loan Tenure (months)", min_value=1, value=int(st.session_state.ui_loan_tenure), key="ui_loan_tenure"
        )
        collateral_options = [
            "Property", "Fixed Deposits", "Stocks/Securities", "Vehicle",
            "Machinery", "Personal Guarantee", "No Collateral"
        ]
        collateral_type = st.selectbox(
            "Collateral Type",
            collateral_options,
            index=_safe_option_index(collateral_options, st.session_state.ui_collateral_type, "Property"),
            key="ui_collateral_type"
        )
    
    with col3:
        interest_rate = st.number_input(
            "Expected Interest Rate (% p.a.)", min_value=0.0, value=float(st.session_state.ui_interest_rate),
            step=0.5, key="ui_interest_rate"
        )
    
    loan_details = {
        'loan_amount': loan_amount,
        'loan_purpose': loan_purpose.lower().replace(" ", "_"),
        'loan_tenure': loan_tenure,
        'collateral_type': collateral_type,
        'interest_rate': interest_rate
    }
    
    # Credit History Section
    st.divider()
    st.subheader("📋 Credit History")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        has_previous_loans = st.checkbox("Has Previous Loans", value=bool(st.session_state.ui_has_previous_loans), key="ui_has_previous_loans")
    
    with col2:
        has_defaults = st.checkbox("Has Previous Defaults", value=bool(st.session_state.ui_has_defaults), key="ui_has_defaults")
    
    with col3:
        tax_options = ["Compliant", "Pending", "Non-Compliant", "Unknown"]
        tax_compliance = st.selectbox(
            "Tax Compliance Status",
            tax_options,
            index=_safe_option_index(tax_options, st.session_state.ui_tax_compliance, "Compliant"),
            key="ui_tax_compliance"
        )
    
    credit_history = {
        'has_previous_loans': has_previous_loans,
        'has_defaults': has_defaults,
        'tax_compliance': tax_compliance.lower()
    }
    
    # Analysis Button
    st.divider()
    
    if st.button("🔍 Analyze Credit Application", type="primary", use_container_width=True):
        with st.spinner("Performing comprehensive credit analysis..."):
            try:
                # Get financial data from session state or use defaults
                fin_data = st.session_state.get('fin_data')
                if fin_data is None:
                    fin_data = ingestion.extract_financials(manual_data={
                        'revenue': 10000000,
                        'profit': 1500000,
                        'debt': 3000000,
                        'equity': 5000000,
                        'assets': 12000000,
                        'liabilities': 7000000
                    })
                
                # Gather external intelligence
                intel = research.get_external_intelligence(company_name)
                
                # Calculate credit score
                credit_score = scorer.calculate_credit_score(
                    fin_data, 
                    intel['risk_signal'],
                    loan_details,
                    business_profile,
                    credit_history
                )
                explanation = scorer.explain_credit_score(
                    fin_data,
                    intel['risk_signal'],
                    loan_details,
                    business_profile,
                    credit_history
                )
                
                # Evaluate fraud risk
                fraud_score, suspicious_entities = fraud_radar.evaluate(
                    fin_data,
                    intel,
                    {},
                    credit_history,
                    loan_details
                )
                
                # Store results in session state
                st.session_state['analysis_results'] = {
                    'company_name': company_name,
                    'fin_data': fin_data,
                    'credit_score': credit_score,
                    'fraud_score': fraud_score,
                    'loan_details': loan_details,
                    'business_profile': business_profile,
                    'credit_history': credit_history,
                    'intel': intel,
                    'explanation': explanation,
                    'suspicious_entities': suspicious_entities
                }
                
                # Display results
                display_analysis_results(
                    company_name, fin_data, credit_score, fraud_score,
                    intel, explanation, suspicious_entities
                )
                
                # === Indian Context Analysis (GST, CIBIL, Working Capital) ===
                st.divider()
                st.subheader("🇮🇳 Indian Context Analysis")
                
                # Create columns for the three Indian modules
                ind_col1, ind_col2, ind_col3 = st.columns(3)
                
                # GST Validation
                with ind_col1:
                    st.markdown("### 🧾 GST Validation")
                    if GST_VALIDATOR_AVAILABLE:
                        try:
                            # Create sample GST data from financial data
                            gstr3b_data = {
                                'period': 'FY2023-24',
                                'total_supplies': fin_data.get('revenue', 0),
                                'tax_liability': fin_data.get('revenue', 0) * 0.18,  # Assume 18% GST
                                'input_tax_credit_claimed': fin_data.get('revenue', 0) * 0.14  # Assume 14% ITC
                            }
                            
                            gst_validator = GSTValidator()
                            gst_result = gst_validator.validate_gst_returns(
                                gstr3b_data=gstr3b_data,
                                gstr2a_data=None,
                                bank_statement=None
                            )
                            
                            gst_color = "green" if gst_result.risk_score < 20 else "orange" if gst_result.risk_score < 50 else "red"
                            st.markdown(f"**Risk Score:** :{gst_color}[{gst_result.risk_score}/100]")
                            st.write(f"Status: {'✅ Valid' if gst_result.is_valid else '⚠️ Issues Found'}")
                            
                            # Store in session state
                            st.session_state['analysis_results']['gst_result'] = {
                                'risk_score': gst_result.risk_score,
                                'is_valid': gst_result.is_valid,
                                'summary': gst_result.summary,
                                'discrepancies': gst_result.discrepancies,
                                'warnings': gst_result.warnings
                            }
                        except Exception as e:
                            st.warning(f"GST Analysis unavailable: {e}")
                    else:
                        st.info("GST Validator not available")
                
                # CIBIL Report
                with ind_col2:
                    st.markdown("### 📋 CIBIL Report")
                    if CIBIL_AVAILABLE:
                        try:
                            cibil_integration = CIBILIntegration()
                            cibil_report = cibil_integration.fetch_cibil_report(
                                company_name=company_name,
                                cin=None  # Define locally if needed
                            )
                            
                            cibil_color = "green" if cibil_report.cibil_score >= 700 else "orange" if cibil_report.cibil_score >= 550 else "red"
                            st.markdown(f"**CIBIL Score:** :{cibil_color}[{cibil_report.cibil_score}/900]")
                            st.write(f"Grade: {cibil_report.score_grade}")
                            st.write(f"Overdue: {cibil_report.overdue_percentage:.1f}%")
                            
                            # Store in session state
                            st.session_state['analysis_results']['cibil_report'] = {
                                'cibil_score': cibil_report.cibil_score,
                                'score_grade': cibil_report.score_grade,
                                'total_outstanding': cibil_report.total_outstanding,
                                'overdue_percentage': cibil_report.overdue_percentage,
                                'recommendation': cibil_report.recommendation
                            }
                        except Exception as e:
                            st.warning(f"CIBIL Analysis unavailable: {e}")
                    else:
                        st.info("CIBIL not available")
                
                # Working Capital Analysis
                with ind_col3:
                    st.markdown("### 📊 Working Capital")
                    if WORKING_CAPITAL_AVAILABLE:
                        try:
                            wc_analyzer = WorkingCapitalAnalyzer()
                            wc_fin_data = {
                                'revenue': fin_data.get('revenue', 0),
                                'cost_of_goods_sold': fin_data.get('revenue', 0) * 0.75,  # Assume 75% COGS
                                'current_assets': fin_data.get('assets', 0) * 0.4,
                                'current_liabilities': fin_data.get('liabilities', 0) * 0.6
                            }
                            
                            wc_result = wc_analyzer.analyze(
                                fin_data=wc_fin_data,
                                industry=business_profile.get('industry', 'manufacturing'),
                                loan_amount=loan_details.get('loan_amount', 0)
                            )
                            
                            wc_color = "green" if wc_result.current_ratio >= 1.5 else "orange" if wc_result.current_ratio >= 1.0 else "red"
                            st.markdown(f"**Current Ratio:** :{wc_color}[{wc_result.current_ratio:.2f}]")
                            st.write(f"Operating Cycle: {wc_result.operating_cycle_days:.0f} days")
                            st.write(f"WC Gap: ₹{wc_result.working_capital_gap:,.0f}")
                            
                            # Store in session state
                            st.session_state['analysis_results']['working_capital'] = {
                                'current_ratio': wc_result.current_ratio,
                                'quick_ratio': wc_result.quick_ratio,
                                'operating_cycle_days': wc_result.operating_cycle_days,
                                'working_capital_gap': wc_result.working_capital_gap,
                                'recommendation': wc_result.recommendation
                            }
                        except Exception as e:
                            st.warning(f"WC Analysis unavailable: {e}")
                    else:
                        st.info("Working Capital Analyzer not available")
                
                # AI Analysis Section
                st.divider()
                st.subheader("🤖 AI-Powered Analysis")
                
                # Create GeminiAnalyzer instance and call the method
                ai = ai_analyzer.GeminiAnalyzer()
                
                with st.spinner("Generating AI insights..."):
                    ai_result = ai.analyze_credit_profile(
                        company_name,
                        fin_data,
                        credit_score,
                        fraud_score,
                        loan_details,
                        business_profile,
                        credit_history,
                        intel
                    )
                    
                    st.success("🤖 AI Analysis Complete")
                    st.markdown(ai_result.get('ai_analysis', ''))
                
            except Exception as e:
                st.error(f"Error during analysis: {str(e)}")
                import traceback
                st.code(traceback.format_exc())


def display_financial_data(fin_data: dict):
    """Display financial data in a formatted way."""
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Revenue", f"₹{fin_data.get('revenue', 0):,.0f}")
        st.metric("Net Profit", f"₹{fin_data.get('profit', 0):,.0f}")
    
    with col2:
        st.metric("Total Debt", f"₹{fin_data.get('debt', 0):,.0f}")
        st.metric("Equity", f"₹{fin_data.get('equity', 0):,.0f}")
    
    with col3:
        st.metric("D/E Ratio", f"{fin_data.get('debt_to_equity', 0):.2f}")
        st.metric("Profit Margin", f"{fin_data.get('profit_margin', 0):.1f}%")
    
    with col4:
        st.metric("Current Ratio", f"{fin_data.get('current_ratio', 0):.2f}")
        st.metric("ROE", f"{fin_data.get('roe', 0):.1f}%")


def display_analysis_results(company_name, fin_data, credit_score, fraud_score, 
                              intel, explanation, suspicious_entities):
    """Display comprehensive analysis results."""
    
    st.divider()
    st.subheader("📈 Analysis Results")
    
    # Score Cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        score_color = "green" if credit_score >= 70 else "orange" if credit_score >= 50 else "red"
        st.markdown(f"""
        <div style="padding: 20px; border-radius: 10px; background-color: #f0f2f6; text-align: center;">
            <h2 style="margin: 0; color: #333;">Credit Score</h2>
            <h1 style="margin: 0; color: {score_color}; font-size: 48px;">{credit_score}/100</h1>
            <p style="margin: 0; color: #666;">{"Low Risk" if credit_score >= 70 else "Medium Risk" if credit_score >= 50 else "High Risk"}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        fraud_color = "green" if fraud_score < 40 else "orange" if fraud_score < 60 else "red"
        st.markdown(f"""
        <div style="padding: 20px; border-radius: 10px; background-color: #f0f2f6; text-align: center;">
            <h2 style="margin: 0; color: #333;">Fraud Risk</h2>
            <h1 style="margin: 0; color: {fraud_color}; font-size: 48px;">{fraud_score}/100</h1>
            <p style="margin: 0; color: #666;">{"Low" if fraud_score < 40 else "Medium" if fraud_score < 60 else "High"} Risk</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        risk_signal = intel.get('risk_signal', 0)
        risk_color = "green" if risk_signal < 30 else "orange" if risk_signal < 60 else "red"
        st.markdown(f"""
        <div style="padding: 20px; border-radius: 10px; background-color: #f0f2f6; text-align: center;">
            <h2 style="margin: 0; color: #333;">External Risk</h2>
            <h1 style="margin: 0; color: {risk_color}; font-size: 48px;">{risk_signal}/100</h1>
            <p style="margin: 0; color: #666;">{"Low" if risk_signal < 30 else "Medium" if risk_signal < 60 else "High"} Risk</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Financial Data
    st.divider()
    st.subheader("💼 Financial Overview")
    display_financial_data(fin_data)
    
    # Score Explanations
    st.divider()
    st.subheader("📝 Score Explanations")
    
    for exp in explanation:
        if exp.startswith("✓"):
            st.success(exp)
        elif exp.startswith("✗"):
            st.error(exp)
        elif exp.startswith("★"):
            st.info(exp)
        else:
            st.warning(exp)
    
    # External Intelligence
    st.divider()
    st.subheader("🔍 External Intelligence")
    
    intel_col1, intel_col2 = st.columns(2)
    
    with intel_col1:
        st.markdown("**News Sentiment:**")
        news = intel.get('news_sentiment', {})
        st.write(f"- Category: {news.get('sentiment_category', 'N/A')}")
        st.write(f"- Score: {news.get('sentiment_score', 0):.2f}")
        st.write(f"- Articles: {news.get('article_count', 0)}")
    
    with intel_col2:
        st.markdown("**Legal & Regulatory:**")
        legal = intel.get('legal_issues', {})
        st.write(f"- Litigation: {'Yes' if legal.get('has_litigation') else 'No'}")
        st.write(f"- Severity: {legal.get('severity', 'N/A')}")
        
        reg = intel.get('regulatory_status', {})
        st.write(f"- Status: {reg.get('status', 'N/A')}")
    
    # Suspicious Entities
    if suspicious_entities:
        st.divider()
        st.warning("⚠️ Suspicious Entities Detected:")
        for entity in suspicious_entities:
            st.write(f"- {entity}")


def five_cs_page():
    """Five Cs Assessment page."""
    st.header("🏅 Five Cs Credit Assessment")
    st.markdown("Comprehensive assessment based on the Five Cs of Credit")
    
    # Check if we have analysis results
    if 'analysis_results' not in st.session_state:
        st.warning("Please complete credit analysis first!")
        if st.button("Go to Credit Analysis"):
            st.rerun()
        return
    
    results = st.session_state['analysis_results']

    # Perform Five Cs Assessment using the function
    with st.spinner("Performing Five Cs Analysis..."):
        five_cs_result = assess_five_cs(
            company_name=results['company_name'],
            fin_data=results['fin_data'],
            credit_history=results['credit_history'],
            loan_details=results['loan_details'],
            business_profile=results['business_profile'],
            officer_notes_score=0,
            research_data=results['intel']
        )
    
    # Display Five Cs Results
    st.subheader("Five Cs Assessment Results")
    
    # Overall Score
    overall_score = five_cs_result.get('overall_score', 0)
    score_color = "green" if overall_score >= 70 else "orange" if overall_score >= 50 else "red"
    
    st.markdown(f"""
    <div style="padding: 20px; border-radius: 10px; background-color: #f0f2f6; text-align: center; margin-bottom: 20px;">
        <h2 style="margin: 0; color: #333;">Overall Five Cs Score</h2>
        <h1 style="margin: 0; color: {score_color}; font-size: 56px;">{overall_score}/100</h1>
    </div>
    """, unsafe_allow_html=True)
    
    # Individual Cs
    cs_names = ['Character', 'Capacity', 'Capital', 'Collateral', 'Conditions']
    
    for cs_name in cs_names:
        cs_key = cs_name.lower()
        if cs_key in five_cs_result:
            cs_data = five_cs_result[cs_key]
            with st.expander(f"📌 {cs_name} - Score: {cs_data.get('score', 0)}/100", expanded=True):
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    st.metric("Score", f"{cs_data.get('score', 0)}/100")
                    st.write(f"**Assessment:** {cs_data.get('assessment', 'N/A')}")
                
                with col2:
                    st.write("**Key Factors:**")
                    for factor in cs_data.get('factors', []):
                        st.write(f"- {factor}")


def research_agent_page():
    """Research Agent page for external intelligence."""
    st.header("🔎 Research Agent")
    st.markdown("Digital Credit Manager - Secondary & Primary Research")
    
    # Reuse extracted/entered company name from Credit Analysis when available.
    st.session_state.setdefault('ui_company_name', "Global Exports Pvt Ltd")
    company_name = st.text_input("Company Name to Research", value=st.session_state.ui_company_name, key="ui_company_name")
    
    if st.button("Run Research", type="primary"):
        with st.spinner("Gathering external intelligence..."):
            # Get external intelligence
            intel = research.get_external_intelligence(company_name)
            
            # Display results
            st.subheader("Research Results")
            
            # Risk Signal
            risk_signal = intel.get('risk_signal', 0)
            st.metric("Overall Risk Signal", f"{risk_signal}/100")
            
            # News Sentiment
            st.subheader("📰 News & Media")
            news = intel.get('news_sentiment', {})
            st.write(f"**Sentiment:** {news.get('sentiment_category', 'N/A')}")
            st.write(f"**Score:** {news.get('sentiment_score', 0):.2f}")
            st.write(f"**Articles Found:** {news.get('article_count', 0)}")
            
            if news.get('headlines'):
                st.write("**Recent Headlines:**")
                for headline in news['headlines'][:5]:
                    st.write(f"- {headline}")
            
            # Legal Issues
            st.subheader("⚖️ Legal Records")
            legal = intel.get('legal_issues', {})
            st.write(f"**Litigation:** {'Yes' if legal.get('has_litigation') else 'No'}")
            st.write(f"**Cases:** {legal.get('case_count', 0)}")
            st.write(f"**Severity:** {legal.get('severity', 'N/A')}")
            
            # Regulatory Status
            st.subheader("📋 Regulatory Compliance")
            reg = intel.get('regulatory_status', {})
            st.write(f"**Status:** {reg.get('status', 'N/A')}")
            st.write(f"**Pending Actions:** {reg.get('pending_actions', 0)}")
            st.write(f"**Total Penalties:** ₹{reg.get('total_penalties', 0):,}")
            
            # Market Indicators
            st.subheader("📊 Market Signals")
            market = intel.get('market_indicators', {})
            st.write(f"**Industry Trend:** {market.get('industry_trend', 'N/A')}")
            st.write(f"**Stock Volatility:** {market.get('stock_volatility', 0):.2f}")
            st.write(f"**Default Probability:** {market.get('default_probability', 0):.2%}")


def gst_validation_page():
    """GST Validation page for Indian context analysis."""
    st.header("🧾 GST Validation")
    st.markdown("Validate GST returns and detect potential circular trading patterns")
    
    if not GST_VALIDATOR_AVAILABLE:
        st.error("GST Validator module not available. Please ensure gst_validator.py is properly installed.")
        return
    
    st.info("Enter GSTR-3B and GSTR-2A data to validate GST compliance")
    
    # Input columns
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("GSTR-3B Data (Monthly Return)")
        gstr3b_period = st.text_input("Period (e.g., FY2023-24 Q3)", value="FY2023-24 Q3")
        gstr3b_sales = st.number_input("Total Supplies (₹)", min_value=0.0, value=50000000.0, step=1000000.0)
        gstr3b_tax_liability = st.number_input("Tax Liability (₹)", min_value=0.0, value=9000000.0, step=100000.0)
        gstr3b_itc = st.number_input("ITC Claimed (₹)", min_value=0.0, value=7000000.0, step=100000.0)
    
    with col2:
        st.subheader("GSTR-2A Data (Auto-drafted)")
        use_gstr2a = st.checkbox("Use GSTR-2A data", value=False)
        
        if use_gstr2a:
            gstr2a_itc = st.number_input("ITC Available in GSTR-2A (₹)", min_value=0.0, value=6500000.0, step=100000.0)
        else:
            gstr2a_itc = gstr3b_itc  # Default to GSTR-3B
    
    # Bank statement validation
    st.divider()
    st.subheader("🏦 Bank Statement Cross-Validation")
    
    use_bank = st.checkbox("Include Bank Statement Validation", value=False)
    
    bank_data = None
    if use_bank:
        col3, col4 = st.columns(2)
        with col3:
            total_credits = st.number_input("Total Bank Credits (₹)", min_value=0.0, value=55000000.0, step=1000000.0)
        with col4:
            cash_deposits = st.number_input("Cash Deposits (₹)", min_value=0.0, value=800000.0, step=50000.0)
        
        bank_data = {
            'total_credits': total_credits,
            'cash_deposits': cash_deposits
        }
    
    # Run validation
    st.divider()
    
    if st.button("🔍 Validate GST Returns", type="primary"):
        with st.spinner("Validating GST returns..."):
            try:
                gstr3b_data = {
                    'period': gstr3b_period,
                    'total_supplies': gstr3b_sales,
                    'tax_liability': gstr3b_tax_liability,
                    'input_tax_credit_claimed': gstr3b_itc
                }
                
                gstr2a_data = {
                    'period': gstr3b_period,
                    'itc_available': gstr2a_itc
                }
                
                validator = GSTValidator()
                result = validator.validate_gst_returns(
                    gstr3b_data=gstr3b_data,
                    gstr2a_data=gstr2a_data if use_gstr2a else None,
                    bank_statement=bank_data
                )
                
                # Display results
                st.divider()
                st.subheader("📊 Validation Results")
                
                # Risk Score
                risk_color = "green" if result.risk_score < 20 else "orange" if result.risk_score < 50 else "red"
                st.markdown(f"""
                <div style="padding: 20px; border-radius: 10px; background-color: #f0f2f6; text-align: center;">
                    <h2 style="margin: 0; color: #333;">GST Risk Score</h2>
                    <h1 style="margin: 0; color: {risk_color}; font-size: 48px;">{result.risk_score}/100</h1>
                    <p style="margin: 0; color: #666;">{'VALID' if result.is_valid else 'VALIDATION FAILED'}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Summary
                st.subheader("Summary")
                st.write(result.summary)
                st.write(f"**Recommendation:** {result.recommendation}")
                
                # Discrepancies
                if result.discrepancies:
                    st.subheader("⚠️ Discrepancies Found")
                    for d in result.discrepancies:
                        st.error(d)
                
                # Warnings
                if result.warnings:
                    st.subheader("⚠️ Warnings")
                    for w in result.warnings:
                        st.warning(w)
                
                # Detailed comparison
                st.subheader("GSTR-2A vs GSTR-3B Comparison")
                comp = result.gstr2a_vs_gstr3b
                comp_col1, comp_col2 = st.columns(2)
                with comp_col1:
                    st.metric("GSTR-3B ITC Claimed", f"₹{comp.get('gstr3b_itc', 0):,.0f}")
                with comp_col2:
                    st.metric("GSTR-2A ITC Available", f"₹{comp.get('gstr2a_itc', 0):,.0f}")
                
                variance = comp.get('variance_percent', 0)
                st.metric("Variance", f"{variance:.1f}%", delta_color="inverse" if variance > 10 else "normal")
                
            except Exception as e:
                st.error(f"Error during validation: {str(e)}")


def cibil_page():
    """CIBIL Commercial Report page."""
    st.header("📋 CIBIL Commercial Report")
    st.markdown("Fetch and analyze CIBIL Commercial credit report")
    
    if not CIBIL_AVAILABLE:
        st.error("CIBIL Integration module not available.")
        return
    
    st.info("Enter company details to fetch CIBIL Commercial report")
    
    # Input fields
    col1, col2 = st.columns(2)
    
    with col1:
        st.session_state.setdefault('ui_company_name', "Global Exports Pvt Ltd")
        st.session_state.setdefault('ui_cin', "")
        company_name = st.text_input("Company Name", value=st.session_state.ui_company_name, key="ui_company_name")
        cin = st.text_input("CIN (Optional)", value=st.session_state.ui_cin, key="ui_cin", help="Company Identification Number")
    
    with col2:
        st.session_state.setdefault('ui_pan', "")
        st.session_state.setdefault('ui_gstin', "")
        pan = st.text_input("PAN (Optional)", value=st.session_state.ui_pan, key="ui_pan", help="Company PAN")
        gstin = st.text_input("GSTIN (Optional)", value=st.session_state.ui_gstin, key="ui_gstin", help="GST Registration Number")
    
    # Fetch report
    st.divider()
    
    if st.button("🔍 Fetch CIBIL Report", type="primary"):
        with st.spinner("Fetching CIBIL Commercial report..."):
            try:
                integration = CIBILIntegration()
                report = integration.fetch_cibil_report(
                    company_name=company_name,
                    cin=cin if cin else None,
                    pan=pan if pan else None,
                    gstin=gstin if gstin else None
                )
                
                # Display results
                st.divider()
                st.subheader("📊 CIBIL Report Summary")
                
                # Score display
                score_color = "green" if report.cibil_score >= 700 else "orange" if report.cibil_score >= 550 else "red"
                grade_colors = {'A': 'green', 'B': 'lightgreen', 'C': 'orange', 'D': 'red', 'E': 'darkred'}
                
                score_col1, score_col2, score_col3 = st.columns(3)
                with score_col1:
                    st.markdown(f"""
                    <div style="padding: 20px; border-radius: 10px; background-color: #f0f2f6; text-align: center;">
                        <h2 style="margin: 0; color: #333;">CIBIL Score</h2>
                        <h1 style="margin: 0; color: {score_color}; font-size: 48px;">{report.cibil_score}</h1>
                        <p style="margin: 0; color: #666;">/900</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with score_col2:
                    grade_color = grade_colors.get(report.score_grade, 'gray')
                    st.markdown(f"""
                    <div style="padding: 20px; border-radius: 10px; background-color: #f0f2f6; text-align: center;">
                        <h2 style="margin: 0; color: #333;">Grade</h2>
                        <h1 style="margin: 0; color: {grade_color}; font-size: 48px;">{report.score_grade}</h1>
                        <p style="margin: 0; color: #666;">{'Excellent' if report.score_grade == 'A' else 'Good' if report.score_grade == 'B' else 'Fair' if report.score_grade == 'C' else 'Poor' if report.score_grade == 'D' else 'Very Poor'}</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with score_col3:
                    overdue_color = "green" if report.overdue_percentage < 5 else "orange" if report.overdue_percentage < 20 else "red"
                    st.markdown(f"""
                    <div style="padding: 20px; border-radius: 10px; background-color: #f0f2f6; text-align: center;">
                        <h2 style="margin: 0; color: #333;">Overdue %</h2>
                        <h1 style="margin: 0; color: {overdue_color}; font-size: 48px;">{report.overdue_percentage:.1f}%</h1>
                        <p style="margin: 0; color: #666;">₹{report.total_overdue:,.0f} overdue</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                # Exposure details
                st.subheader("💰 Credit Exposure")
                exp_col1, exp_col2, exp_col3 = st.columns(3)
                with exp_col1:
                    st.metric("Total Outstanding", f"₹{report.total_outstanding:,.0f}")
                with exp_col2:
                    st.metric("Total Overdue", f"₹{report.total_overdue:,.0f}")
                with exp_col3:
                    st.metric("Credit History", f"{report.credit_history_length} months")
                
                # Account details
                st.subheader("📋 Account Summary")
                acc_col1, acc_col2 = st.columns(2)
                with acc_col1:
                    st.metric("Number of Accounts", report.number_of_accounts)
                with acc_col2:
                    st.metric("Defaults on Record", report.number_of_defaults)
                
                # Alerts
                if report.alerts:
                    st.subheader("⚠️ Alerts")
                    for alert in report.alerts:
                        if "high" in alert.lower() or "🚨" in alert:
                            st.error(alert)
                        else:
                            st.warning(alert)
                
                # Risk indicators
                if report.risk_indicators:
                    st.subheader("🚩 Risk Indicators")
                    for indicator in report.risk_indicators:
                        st.write(f"• {indicator}")
                
                # Recommendation
                st.divider()
                st.subheader("📝 Recommendation")
                if "approve" in report.recommendation.lower():
                    st.success(report.recommendation)
                elif "decline" in report.recommendation.lower():
                    st.error(report.recommendation)
                else:
                    st.warning(report.recommendation)
                
                # Score impact
                st.subheader("📈 Impact on Lending Decision")
                impact = integration.get_credit_score_impact(report.cibil_score)
                
                imp_col1, imp_col2, imp_col3, imp_col4 = st.columns(4)
                with imp_col1:
                    st.metric("Max Loan Multiplier", f"{impact['max_loan_amount_multiplier']}x")
                with imp_col2:
                    st.metric("Rate Modifier", f"{impact['interest_rate_modifier']:+.1f}%")
                with imp_col3:
                    st.metric("Collateral Required", "Yes" if impact['collateral_requirement'] else "No")
                with imp_col4:
                    st.metric("Tenor Modifier", f"{impact['tenor_modifier']:.1f}x")
                
            except Exception as e:
                st.error(f"Error fetching CIBIL report: {str(e)}")


def working_capital_page():
    """Working Capital Analysis page."""
    st.header("📊 Working Capital Analysis")
    st.markdown("Analyze operating cycle, liquidity metrics, and working capital requirements")
    
    if not WORKING_CAPITAL_AVAILABLE:
        st.error("Working Capital Analyzer module not available.")
        return
    
    st.info("Enter financial details to analyze working capital position")
    
    # Input fields
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Financial Data")
        revenue = st.number_input("Annual Revenue (₹)", min_value=0.0, value=50000000.0, step=1000000.0)
        cogs = st.number_input("Cost of Goods Sold (₹)", min_value=0.0, value=37500000.0, step=1000000.0, help="Leave empty to auto-calculate")
        current_assets = st.number_input("Current Assets (₹)", min_value=0.0, value=20000000.0, step=500000.0)
        current_liabilities = st.number_input("Current Liabilities (₹)", min_value=0.0, value=12000000.0, step=500000.0)
    
    with col2:
        st.subheader("Working Capital Components")
        cash_equivalents = st.number_input("Cash & Equivalents (₹)", min_value=0.0, value=3000000.0, step=100000.0)
        accounts_receivable = st.number_input("Accounts Receivable (₹)", min_value=0.0, value=6250000.0, step=100000.0, help="Leave empty to auto-calculate")
        inventory = st.number_input("Inventory (₹)", min_value=0.0, value=6200000.0, step=100000.0, help="Leave empty to auto-calculate")
        accounts_payable = st.number_input("Accounts Payable (₹)", min_value=0.0, value=3100000.0, step=100000.0, help="Leave empty to auto-calculate")
    
    # Industry selection
    industry = st.selectbox(
        "Industry Sector",
        ["manufacturing", "trading", "it_services", "construction", "textile", "retail", "healthcare"],
        index=0,
        help="Select industry for benchmark comparison"
    )
    
    # Loan details
    st.divider()
    st.subheader("Loan Details (Optional)")
    loan_col1, loan_col2 = st.columns(2)
    with loan_col1:
        loan_amount = st.number_input("Requested Loan Amount (₹)", min_value=0.0, value=0.0, step=100000.0)
    with loan_col2:
        loan_purpose = st.selectbox("Loan Purpose", ["Select...", "Working Capital", "Term Loan", "Both"], index=0)
    
    # Analyze
    st.divider()
    
    if st.button("🔍 Analyze Working Capital", type="primary"):
        with st.spinner("Analyzing working capital position..."):
            try:
                # Prepare financial data
                fin_data = {
                    'revenue': revenue,
                    'cost_of_goods_sold': cogs if cogs > 0 else None,
                    'current_assets': current_assets,
                    'current_liabilities': current_liabilities,
                    'cash_and_equivalents': cash_equivalents,
                    'accounts_receivable': accounts_receivable if accounts_receivable > 0 else None,
                    'inventory': inventory if inventory > 0 else None,
                    'accounts_payable': accounts_payable if accounts_payable > 0 else None
                }
                
                # Run analysis
                analyzer = WorkingCapitalAnalyzer()
                result = analyzer.analyze(
                    fin_data=fin_data,
                    industry=industry,
                    loan_amount=loan_amount
                )
                
                # Display results
                st.divider()
                st.subheader("📊 Analysis Results")
                
                # Key metrics
                metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
                with metric_col1:
                    st.metric("Operating Cycle", f"{result.operating_cycle_days:.0f} days")
                with metric_col2:
                    st.metric("Current Ratio", f"{result.current_ratio:.2f}")
                with metric_col3:
                    st.metric("Quick Ratio", f"{result.quick_ratio:.2f}")
                with metric_col4:
                    st.metric("CCC", f"{result.cash_conversion_cycle:.0f} days")
                
                # Working Capital Position
                st.subheader("💰 Working Capital Position")
                wc_col1, wc_col2, wc_col3 = st.columns(3)
                with wc_col1:
                    st.metric("WC Requirement", f"₹{result.working_capital_requirement:,.0f}")
                with wc_col2:
                    st.metric("Current WC", f"₹{result.current_working_capital:,.0f}")
                with wc_col3:
                    delta_color = "normal" if result.working_capital_gap < 0 else "inverse"
                    st.metric("WC Gap", f"₹{result.working_capital_gap:,.0f}", delta_color=delta_color)
                
                # Risk Assessment
                if result.risk_flags:
                    st.subheader("⚠️ Risk Flags")
                    for flag in result.risk_flags:
                        st.error(flag)
                
                # Summary
                if result.analysis_summary:
                    st.subheader("✅ Positive Indicators")
                    for item in result.analysis_summary:
                        st.success(item)
                
                # Recommendation
                st.divider()
                st.subheader("📝 Recommendation")
                rec_color = "green" if "approve" in result.recommendation.lower() else "orange" if "caution" in result.recommendation.lower() else "red"
                st.markdown(f":{rec_color}[**{result.recommendation}**]")
                
                # Max working capital loan eligibility
                if loan_amount > 0 or True:  # Always show
                    st.subheader("🏦 Working Capital Loan Eligibility")
                    eligibility = analyzer.calculate_max_working_capital_loan(
                        fin_data=fin_data,
                        industry=industry
                    )
                    
                    elig_col1, elig_col2, elig_col3 = st.columns(3)
                    with elig_col1:
                        st.metric("Max by Turnover (25%)", f"₹{eligibility['max_by_turnover_25pct']:,.0f}")
                    with elig_col2:
                        st.metric("Max by WC Gap", f"₹{eligibility['max_by_wc_gap']:,.0f}")
                    with elig_col3:
                        st.metric("Recommended Max", f"₹{eligibility['recommended_max']:,.0f}", delta_color="normal")
                    
                    st.caption("*As per RBI guidelines for working capital loans")
                
            except Exception as e:
                st.error(f"Error during analysis: {str(e)}")
                import traceback
                st.code(traceback.format_exc())


def cam_generator_page():
    """CAM Generator page."""
    st.header("📄 Credit Appraisal Memo (CAM)")
    st.markdown("Generate professional CAM documents")
    
    # Check for analysis results
    if 'analysis_results' not in st.session_state:
        st.warning("Please complete credit analysis first!")
        return
    
    results = st.session_state['analysis_results']

    # Generate Five Cs Assessment
    five_cs_result = assess_five_cs(
        company_name=results['company_name'],
        fin_data=results['fin_data'],
        credit_history=results['credit_history'],
        loan_details=results['loan_details'],
        business_profile=results['business_profile'],
        officer_notes_score=0,
        research_data=results['intel']
    )

    # Generate recommendation using the convenience function
    recommendation = get_recommendation(
        company_name=results['company_name'],
        five_cs_result=five_cs_result,
        fin_data=results['fin_data'],
        loan_details=results['loan_details'],
        fraud_score=results['fraud_score'],
        research_data=results['intel'],
        officer_adjustment=0
    )
    
    # Display preview
    st.subheader("CAM Preview")
    
    # Executive Summary
    st.markdown("### Executive Summary")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.metric("Credit Score", f"{results['credit_score']}/100")
        st.metric("Fraud Risk", f"{results['fraud_score']}/100")
    
    with col2:
        st.metric("Recommendation", "APPROVED" if recommendation.approved else "NOT APPROVED")
        st.metric("Recommended Amount", f"₹{recommendation.recommended_amount:,.0f}")
    
    # Financial Summary
    st.subheader("Financial Summary")
    fin_data = results['fin_data']
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Revenue", f"₹{fin_data.get('revenue', 0):,.0f}")
        st.metric("Net Profit", f"₹{fin_data.get('profit', 0):,.0f}")
    with col2:
        st.metric("Total Debt", f"₹{fin_data.get('debt', 0):,.0f}")
        st.metric("Equity", f"₹{fin_data.get('equity', 0):,.0f}")
    with col3:
        st.metric("D/E Ratio", f"{fin_data.get('debt_to_equity', 0):.2f}")
        st.metric("Profit Margin", f"{fin_data.get('profit_margin', 0):.1f}%")
    
    # Generate CAM Button
    st.divider()
    
    if st.button("Generate CAM Document", type="primary"):
        with st.spinner("Generating CAM document..."):
            try:
                cam_path = cam_generator.generate_cam(
                    results['company_name'],
                    five_cs_result,
                    recommendation,
                    fin_data=results['fin_data'],
                    loan_details=results['loan_details'],
                    business_profile=results['business_profile'],
                    credit_history=results['credit_history'],
                    research_data=results['intel']
                )
                
                st.success(f"CAM generated successfully: {cam_path}")
                
                # Try to read and display the content
                try:
                    with open(cam_path, 'r') as f:
                        st.download_button(
                            label="Download CAM Document",
                            data=f,
                            file_name=cam_path,
                            mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                        )
                except:
                    st.info("CAM document saved. Check the file in the current directory.")
                    
            except Exception as e:
                st.error(f"Error generating CAM: {str(e)}")


def settings_page():
    """Settings page."""
    st.header("⚙️ Settings")
    
    st.subheader("API Configuration")
    st.success("✅ AI Analysis: Fully Automatic (No API key needed)")
    st.info("GeminiAnalyzer handles API + fallback seamlessly")
    
    # Display environment info
    st.subheader("Environment")
    st.write(f"Python Version: {sys.version}")
    st.write(f"Working Directory: {os.getcwd()}")
    
    # Module versions
    st.subheader("Module Status")
    
    # Check if API key is set
    api_key_set = 'api_key' in st.session_state and st.session_state.get('api_key') is not None
    
    # Core modules
    st.markdown("### Core Modules")
    core_modules = {
        "ingestion": "✅ Available",
        "research": "✅ Available",
        "scorer": "✅ Available",
        "fraud_radar": "✅ Available",
        "ai_analyzer": "✅ Available" + (" (Gemini API key needed)" if not api_key_set else " (Full)"),
        "cam_generator": "✅ Available",
        "five_cs": "✅ Available",
        "recommendation_engine": "✅ Available"
    }
    
    for module, status in core_modules.items():
        st.write(f"**{module}:** {status}")
    
    # Indian Context modules
    st.markdown("### Indian Context Modules")
    indian_modules = {
        "gst_validator": "✅ Available" if GST_VALIDATOR_AVAILABLE else "❌ Not Available",
        "cibil_integration": "✅ Available" if CIBIL_AVAILABLE else "❌ Not Available",
        "working_capital": "✅ Available" if WORKING_CAPITAL_AVAILABLE else "❌ Not Available"
    }
    
    for module, status in indian_modules.items():
        st.write(f"**{module}:** {status}")


if __name__ == "__main__":
    # Initialize session state
    if 'fin_data' not in st.session_state:
        st.session_state['fin_data'] = None
    if 'analysis_results' not in st.session_state:
        st.session_state['analysis_results'] = None
    if 'api_key' not in st.session_state:
        st.session_state['api_key'] = None
    
    main()

