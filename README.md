# 🧠 MemoryMate AI

> A bilingual AI-powered educational memory-support application built with Streamlit.

## 👤 Participant Information

| Field | Value |
|---|---|
| **Full Name** | Fatma Khalil Mohamed |
| **Project Name** | MemoryMate AI |
| **GitHub Username** | [fatmakhalilmohamed](https://github.com/fatmakhalilmohamed) |
| **Challenge Batch** | June–July 2026 |
| **Training Program** | Large Language Models (LLMs) Program |
| **Organization** | Edrak for AI – Tips Hindawi |

---

## 📖 Project Overview

**MemoryMate AI** is a bilingual educational assistant designed to support daily memory care in English and Arabic.

It helps organize medicines, appointments, routines, reminders, uploaded PDF documents, and patient-related information. The project combines Streamlit, SQLite, LangChain, FAISS, Hugging Face models, structured AI responses, analytics, voice-response simulation, and an educational face-similarity feature.

> [!IMPORTANT]
> MemoryMate AI is an educational prototype. It does not diagnose diseases, change medication or doses, replace a doctor or caregiver, or provide emergency medical services.

---

## ✨ Main Features

- Bilingual English and Arabic interface
- Patient dashboard with daily status and upcoming appointment
- Medicine tracking with taken and pending states
- Appointment management
- Daily routine tracking
- Smart notifications and optional reminder sound
- AI chat grounded in stored patient information
- Structured AI output using Pydantic
- PDF upload, extraction, indexing, and FAISS retrieval
- AI-generated daily summary
- SQLite-based analytics
- Voice-response simulation
- Educational face visual-similarity demonstration
- Local fine-tuned Hugging Face model support

---

## 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| **Language** | Python |
| **Interface** | Streamlit |
| **Database** | SQLite |
| **LLM Framework** | LangChain |
| **Models** | Hugging Face Transformers |
| **Retrieval** | FAISS, Sentence Transformers |
| **Structured Output** | Pydantic |
| **Data and Analytics** | Pandas |
| **Fine-Tuning** | LoRA fine-tuning on Kaggle |

---

## 📂 Project Structure

```text
MemoryMate/
├── app.py
├── README.md
├── requirements.txt
├── ai/
├── assets/
│   └── screenshots/
├── database/
├── pages/
├── rag/
├── services/
└── utils/
```

---

## ⚙️ Installation

```bash
git clone https://github.com/fatmakhalilmohamed/MemoryMate-AI.git
cd MemoryMate-AI
python -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the application:

```bash
python -m streamlit run app.py
```

---

# 📸 Demo

## Home Dashboard

![MemoryMate AI home overview](assets/screenshots/home-overview.png.png)

![MemoryMate AI home details](assets/screenshots/Screenshot%202026-07-24%20172018.png)

---

## Daily Support Modules

### Medicines and Appointments

<table>
<tr>
<td width="50%" valign="top">

**Medicines**

<img src="assets/screenshots/medicines.png.png" alt="Medicines page" width="100%">

</td>
<td width="50%" valign="top">

**Appointments**

<img src="assets/screenshots/Appointments%20page.png" alt="Appointments page" width="100%">

</td>
</tr>
</table>

### Daily Routine and Notifications

<table>
<tr>
<td width="50%" valign="top">

**Daily Routine**

<img src="assets/screenshots/Screenshot%202026-07-24%20172119.png" alt="Daily routine page" width="100%">

</td>
<td width="50%" valign="top">

**Notifications**

<img src="assets/screenshots/Screenshot%202026-07-24%20173020.png" alt="Notifications page" width="100%">

</td>
</tr>
</table>

---

## Bilingual AI Chat

<table>
<tr>
<td width="50%" valign="top">

**English Interface**

<img src="assets/screenshots/Screenshot%202026-07-24%20172326.png" alt="English AI chat" width="100%">

</td>
<td width="50%" valign="top">

**Arabic Interface**

<img src="assets/screenshots/Screenshot%202026-07-24%20172603.png" alt="Arabic AI chat" width="100%">

</td>
</tr>
</table>

---

## Document RAG and Daily Summary

<table>
<tr>
<td width="50%" valign="top">

**PDF Upload and FAISS Indexing**

<img src="assets/screenshots/Screenshot%202026-07-24%20172638.png" alt="Upload documents page" width="100%">

</td>
<td width="50%" valign="top">

**AI Daily Summary**

<img src="assets/screenshots/Screenshot%202026-07-24%20172800.png" alt="Daily summary page" width="100%">

</td>
</tr>
</table>

---

## Analytics Dashboard

<img src="assets/screenshots/Screenshot%202026-07-24%20173059.png" alt="Analytics dashboard" width="100%">

---

## Bilingual Voice Chat Simulation

<table>
<tr>
<td width="50%" valign="top">

**English Interface**

<img src="assets/screenshots/Screenshot%202026-07-24%20173342.png" alt="English voice chat simulation" width="100%">

</td>
<td width="50%" valign="top">

**Arabic Interface**

<img src="assets/screenshots/Screenshot%202026-07-24%20173544.png" alt="Arabic voice chat simulation" width="100%">

</td>
</tr>
</table>

---

## Educational Face Recognition Demo

<table>
<tr>
<td width="50%" valign="top">

**Register a Known Person**

<img src="assets/screenshots/Screenshot%202026-07-24%20173640.png" alt="Register a known person" width="100%">

</td>
<td width="50%" valign="top">

**Recognize a Face**

<img src="assets/screenshots/Screenshot%202026-07-24%20173717.png" alt="Recognize a face" width="100%">

</td>
</tr>
</table>

> [!WARNING]
> This face feature is an educational visual-similarity demonstration only. It must not be used for security, identity verification, or medical decisions.

---

## 🤖 AI Concepts Demonstrated

- Prompt engineering
- Structured output parsing
- Pydantic validation
- Retrieval-Augmented Generation
- FAISS vector search
- Sentence Transformer embeddings
- Hugging Face model integration
- Local fine-tuned model loading
- LoRA fine-tuning
- Bilingual response handling
- SQLite-grounded factual answers
- Deterministic safety rules

---

## 📈 Results

The completed application demonstrates an integrated AI workflow combining persistent patient information, bilingual interaction, document retrieval, structured generation, reminders, analytics, and daily support features in one Streamlit application.

---

## 🔮 Future Improvements

- Secure login and multiple patient profiles
- Real speech-to-text input
- Caregiver accounts and remote access
- Improved medical-document extraction
- Cloud deployment
- Encrypted storage for sensitive information
- Calendar and mobile notification integration

---

## 📄 License

This project is shared for educational and portfolio purposes.

---

## 👩‍💻 Author

**Fatma Khalil Mohamed**

GitHub: [fatmakhalilmohamed](https://github.com/fatmakhalilmohamed)
