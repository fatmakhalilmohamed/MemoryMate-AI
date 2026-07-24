# Step 1 — Foundation Repair

## Goal

Make the existing Streamlit project start reliably before adding or replacing AI code.

## Fixed in this step

- Removed page-level `st.set_page_config()` calls.
- Converted every page into an import-safe `show_*()` function.
- Replaced the broken manual router with `st.Page` and `st.navigation`.
- Corrected the missing `services.chat_service` module.
- Made AI chains load lazily instead of loading the LLM at application startup.
- Added project-root-based configuration in `utils/settings.py`.
- Added safe and atomic JSON writes.
- Added secure PDF filename handling and a file-size limit.
- Added appointment loading and next-appointment selection.
- Added package `__init__.py` files and corrected `ai/init__.py`.
- Added `.gitignore` rules so `.venv`, IDE files, models, indexes, and uploads are not committed.
- Added a lightweight foundation verification script.

## Run this step

From the project root:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install --upgrade pip
py -m pip install -r requirements-core.txt
py scripts\verify_foundation.py
py -m streamlit run app.py
```

The AI chat, RAG indexing, structured output parser, and fine-tuned model will be repaired in later steps. The foundation is intentionally isolated first so UI and data errors do not get mixed with model errors.
