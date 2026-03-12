"""
IntelliCredit Prototype - Complete UI with Raw Code Display & 3 Pillar Workflow
"""

import streamlit as st
import os
import sys
from pathlib import Path
import time

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

# Core imports
from models import ingestion, research_agent as research, ai_analyzer, cam_generator, gst_validator, working_capital, cibil_integration
from models.five_cs import assess_five_cs
from models.recommendation_engine import get_recommendation
from models.officer_portal import OfficerPortal, create_portal

st.set_page_config(
    page_title="IntelliCredit - AI Credit Decisioning Engine",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

@st.cache_data
def read_file_content(file_path):
    """Read file content for raw code display."""
    try:
        with open(file_path, 'r') as f:
            return f.read()
    except:
        return f"# Could not read {file_path}"

def main():
    st.title("🏦 IntelliCredit Prototype")
    st.markdown("**AI-Powered Credit Decisioning Engine** - Matching full specification with Gemini AI integration")
    
    # Sidebar
    with st.sidebar:
        st.header("🛠️ Controls")
        api_key = st.text_input("Gemini API Key (optional - using hardcoded)", type="password")
        st.info("✅ Gemini already configured via config/.env")
        
        st.header("📁 Raw Code")
        show_codes = st.multiselect(
            "Show source code for:",
            ["ai_analyzer.py", "ingestion.py", "research_agent.py", "five_cs.py", "cam_generator.py"],
            default=[]
        )
        
        if st.button("🔄 Refresh Modules"):
            st.cache_data.clear()
            st.rerun()
    
    # Main tabs - 3 Pillars + Raw Code
    tab1, tab2, tab3, tab4, tab_code = st.tabs(["📥 Pillar 1: Data Ingestor", "🔍 Pillar 2: Research Agent", "👤 Pillar 3: Officer Portal + Rec Engine", "📄 CAM Generator", "💻 Raw Code Display"])
    
    with tab1:
        st.header("Pillar 1: Data Ingestor (Multi-Format)")
        st.markdown("**Unstructured Parsing** - PDF annual reports, legal notices + **Structured Synthesis**")
        
        col1, col2 = st.columns(2)
        
        with col1:
            uploaded_file = st.file_uploader("Upload PDF (Annual Report/Legal Doc)", type=['pdf'])
            use_ai = st.checkbox("Use Gemini AI Parsing", value=True)
        
        if uploaded_file or st.button("Demo Data"):
            with st.spinner("Ingesting documents..."):
                if uploaded_file:
                    fin_data = ingestion.extract_financials(uploaded_file, use_ai=use_ai)
                else:
                    fin_data = ingestion._get_default_financials()
                
                st.session_state.fin_data = fin_data
                st.success("✅ Data Ingested Successfully")
            
            # Auto-run full pipeline with extracted data (minimal addition)
            with st.spinner("Running automatic analysis pipeline..."):
                company_name = fin_data.get('company_name', 'Demo Company')
                
                # Auto-research
                intel = research.research_company(company_name, [], 'manufacturing')
                st.session_state.intel = intel
                
                # Auto-GST (sample data from extracted revenue)
                gst_data = {
                    'total_supplies': fin_data.get('revenue', 0) * 0.1,
                    'input_tax_credit_claimed': fin_data.get('revenue', 0) * 0.02,
                    'tax_liability': fin_data.get('revenue', 0) * 0.03
                }
                st.session_state.gst_result = gst_validator.validate_gst_returns(gstr3b_data=gst_data)
                
                # Auto-WC
                st.session_state.wc_analysis = working_capital.analyze_working_capital(fin_data=fin_data)
                
                # Auto-CIBIL
                cin = fin_data.get('cin')
                st.session_state.cibil_report = cibil_integration.fetch_cibil_report(
                    company_name=company_name, cin=cin
                )
                st.success("🚀 Full pipeline complete!")
                
                # Show extracted extras
                if fin_data.get('gstin'):
                    st.info(f"Extracted GSTIN: {fin_data['gstin']}")
                if fin_data.get('risks'):
                    st.warning("PDF Risks: " + "; ".join(fin_data['risks']))
            
            # Display extracted data (unchanged)
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                st.metric("Revenue", f"₹{fin_data.get('revenue', 0):,.0f}")
                st.metric("Profit", f"₹{fin_data.get('profit', 0):,.0f}")
            with col_b:
                st.metric("Debt", f"₹{fin_data.get('debt', 0):,.0f}")
                st.metric("Equity", f"₹{fin_data.get('equity', 0):,.0f}")
            with col_c:
                st.metric("D/E", f"{fin_data.get('debt_to_equity', 0):.2f}")
                st.metric("Margin", f"{fin_data.get('profit_margin', 0):.1f}%")
    
    with tab2:
        st.header("Pillar 2: Research Agent (Digital Credit Manager)")
        st.markdown("**Web-scale secondary research** + sector RBI regs/litigation")
        
        col1, col2 = st.columns(2)
        with col1:
            company = st.text_input("Company Name", value="Global Exports Pvt Ltd")
            directors = st.text_input("Directors (comma separated)", value="John Doe, Jane Smith")
            industry = st.selectbox("Industry", ["Manufacturing", "NBFC", "Real Estate", "IT Services"])
        
        if st.button("🚀 Run Research", type="primary"):
            with st.spinner("Conducting Gemini-powered research..."):
                directors_list = [d.strip() for d in directors.split(',') if d.strip()]
                intel = research.research_company(company, directors_list, industry)
                st.session_state.intel = intel
                st.success("✅ Research Complete")
                
                # Key metrics
                st.metric("Risk Score", f"{intel.get('overall_risk_score', 0)}/100")
                st.json({"Risk Signals": intel.get('risk_signals', [])})
    
    with tab3:
        st.header("Pillar 3: Recommendation Engine + Officer Portal")
        st.markdown("**Primary insights + ML recommendation + 5 Cs**")
        
        if 'fin_data' not in st.session_state or 'intel' not in st.session_state:
            st.warning("Run Pillars 1 & 2 first!")
            st.stop()
        
        # Officer Portal
        if 'portal' not in st.session_state:
            st.session_state.portal = create_portal()
        
        portal = st.session_state.portal
        
        note_category = st.selectbox("Note Category", list(portal.CATEGORIES.keys()))
        note_subject = st.text_input("Subject")
        note_content = st.text_area("Observation")
        adjustment = st.slider("Score Adjustment", -20, 20, 0)
        
        if st.button("Add Officer Note"):
            portal.add_note(note_category, note_subject, note_content, 'positive' if adjustment > 0 else 'negative', adjustment)
            st.success("Note added!")
        
        st.subheader("Officer Summary")
        summary = portal.get_summary()
        st.metric("Total Adjustment", f"{summary['total_adjustment']:+d}")
        st.metric("Notes", summary['total_notes'])
        
        # Company/Loan inputs
        company = st.text_input("Company", value=st.session_state.intel.get('company_name', 'Demo Corp'))
        loan_amount = st.number_input("Loan Amount", value=5000000.0)
        
        business_profile = {'industry': 'manufacturing'}
        loan_details = {'loan_amount': loan_amount}
        
        if st.button("Generate Recommendation", type="primary"):
            with st.spinner("Running 5 Cs + Recommendation..."):
                # 5 Cs
                five_cs_result = assess_five_cs(
                    company_name=company,
                    fin_data=st.session_state.fin_data,
                    business_profile=business_profile,
                    loan_details=loan_details,
                    research_data=st.session_state.intel,
                    officer_notes_score=portal.get_total_adjustment()
                )
                st.session_state.five_cs = five_cs_result
                
                # Recommendation
                rec = get_recommendation(
                    company_name=company,
                    five_cs_result=five_cs_result,
                    fin_data=st.session_state.fin_data,
                    loan_details=loan_details
                )
                st.session_state.rec = rec
                
                st.success("✅ Recommendation Generated")
                
                # Display
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("5 Cs Score", f"{five_cs_result['overall_score']}/100")
                with col2:
                    st.metric("Recommended Amount", f"₹{rec.recommended_amount:,.0f}")
                with col3:
                    st.metric("Interest Rate", f"{rec.interest_rate:.2f}%")
                
                if rec.approved:
                    st.success("**APPROVED**")
                else:
                    st.error("**DECLINED**")
    
    with tab4:
        st.header("Credit Appraisal Memo Generator")
        if 'five_cs' not in st.session_state or 'rec' not in st.session_state:
            st.warning("Run Pillar 3 first!")
            st.stop()
        
        if st.button("📄 Generate CAM"):
            with st.spinner("Generating professional CAM..."):
                path = cam_generator.generate_cam(
                    st.session_state.rec.company_name or "Demo Corp",
                    st.session_state.five_cs,
                    st.session_state.rec,
                    st.session_state.fin_data
                )
                st.success(f"CAM Generated: {path}")
                
                with open(path, "rb") as f:
                    st.download_button(
                        "Download CAM",
                        f.read(),
                        f"CAM_{int(time.time())}.docx"
                    )
    
    with tab_code:
        st.header("💻 Raw Source Code")
        for code_file in show_codes:
            path = f"models/{code_file}"
            if os.path.exists(path):
                st.code(read_file_content(path), language="python")
            else:
                st.warning(f"File not found: {path}")
    
    # Footer
    st.markdown("---")
    st.markdown("**Status**: All 3 pillars implemented with Gemini AI. Raw code display active. Ready to demo!")

if __name__ == "__main__":
    main()

