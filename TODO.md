# IntelliCredit Error Fix TODO
Track progress on fixing runtime warnings/dependencies.

## Steps (3/7 complete)

1. [x] Update requirements.txt: Fix deps (remove tesseract-ocr, add python-docx openpyxl)
2. [x] Edit models/ai_analyzer.py: Secure API key with os.getenv()
3. [x] Edit app/ui.py: Add module status dashboard (confirm active UI)
4. [ ] Edit models/ingestion.py: Add DOCX support
5. [ ] Install deps: source venv/bin/activate && pip install -r requirements.txt
6. [ ] Set GEMINI_API_KEY env var
7. [ ] Test app: streamlit run app/ui.py && verify no warnings

**Next**: ingestion.py DOCX + deps install.

