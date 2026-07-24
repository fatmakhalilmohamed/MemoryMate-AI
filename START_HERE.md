# Start here — Streamlit final build

This build completes the Streamlit application before the Kaggle fine-tuning
and ngrok submission steps.

## 1. Open the project

Open the inner `MemoryMate-AI-Lite` folder in PyCharm and select Python 3.10.

## 2. Install dependencies

For the tested RTX 3050 / CUDA 12.4 setup:

```powershell
python -m pip install --upgrade pip setuptools wheel
python -m pip install --no-cache-dir -r requirements-gpu-cu124.txt
```

The GPU requirements file also installs `requirements.txt`.

## 3. Verify the final Streamlit services

```powershell
python -m pip check
python scripts\verify_foundation.py
python scripts\test_streamlit_services.py
python -m scripts.test_quality_guard
python -m scripts.test_model_loader
python -m scripts.test_langchain_llm
python -m scripts.test_structured_chain
```

## 4. Run Streamlit

```powershell
python -m streamlit run app.py
```

## Included Streamlit features

- English/Arabic language buttons and RTL layout
- SQLite patient memory
- Medicines and routine with **Taken/Complete** and **Undo**
- Automatic once-per-day status reset
- RAG-enabled LangChain AI Chat
- PDF upload, chunking, embeddings, and persistent FAISS indexing
- Daily AI summary
- Localized in-app notifications
- Bilingual analytics
- Voice chat simulation
- Offline educational face-similarity demo

A test PDF is included at:

```text
sample_documents/MemoryMate_Demo_Prescription.pdf
```

## After Streamlit passes

The remaining submission steps are:

1. Run `training/kaggle_training.ipynb` on Kaggle.
2. Download the LoRA adapter to `models/memorymate-finetuned`.
3. Set `USE_FINE_TUNED_MODEL=true` in `config.env`.
4. Run evaluation.
5. Configure and run ngrok.
6. Capture screenshots and create the submission ZIP.
