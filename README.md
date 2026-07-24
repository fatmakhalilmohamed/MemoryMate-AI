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

It helps organize medicines, appointments, daily routines, reminders, uploaded PDF documents, and patient-related information. The project combines Streamlit, SQLite, LangChain, FAISS, Hugging Face models, structured AI responses, analytics, voice-response simulation, and an educational face-similarity feature.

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
- Medicine and appointment import from documents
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
| **Document Processing** | PDF extraction and indexing |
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

### 1. Clone the repository

```bash
git clone https://github.com/fatmakhalilmohamed/MemoryMate-AI.git
cd MemoryMate-AI
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate it on Windows

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Optional local fine-tuned model

Create a `.env` file in the project root:

```env
MEMORYMATE_MODEL_PATH=C:\path\to\memorymate_flan_t5_model
```

### 6. Run the app

```bash
python -m streamlit run app.py
```

---

## 🚀 Usage

1. Open **Home** to review the patient profile and daily progress.
2. Use **Medicines** to manage medicine status.
3. Use **Appointments** to review or delete appointments.
4. Use **Daily Routine** to manage daily tasks.
5. Ask questions through **AI Chat** in English or Arabic.
6. Upload PDFs through **Upload Documents**.
7. Generate a grounded **Daily Summary**.
8. Review **Notifications** and reminder sound.
9. View adherence information through **Analytics**.
10. Explore the educational voice and face features.

---

# 📸 Demo

## Home Dashboard

![MemoryMate AI home dashboard](assets/screenshots/Screenshot%202026-07-24%20172018.png)

---

## Daily Support Modules

### Medicines and Appointments

<table>
<tr>
<td width="50%" valign="top">

**Medicines**

![Medicines management](assets/screenshots/Screenshot%202026-07-24%20172101.png)

</td>
<td width="50%" valign="top">

**Appointments**

![Appointments management](assets/screenshots/Screenshot%202026-07-24%20172119.png)

</td>
</tr>
</table>

### Daily Routine and Notifications

<table>
<tr>
<td width="50%" valign="top">

**Daily Routine**

![Daily routine tracking](assets/screenshots/Screenshot%202026-07-24%20172326.png)

</td>
<td width="50%" valign="top">

**Notifications**

![Notifications](assets/screenshots/Screenshot%202026-07-24%20173020.png)

</td>
</tr>
</table>

---

## Bilingual AI Chat

<table>
<tr>
<td width="50%" valign="top">

**English Interface**

![English AI chat](assets/screenshots/Screenshot%202026-07-24%20172603.png)

</td>
<td width="50%" valign="top">

**Arabic Interface**

![Arabic AI chat](assets/screenshots/Screenshot%202026-07-24%20172638.png)

</td>
</tr>
</table>

---

## Document RAG and Daily Summary

<table>
<tr>
<td width="50%" valign="top">

**PDF Upload and FAISS Indexing**

![Upload documents](assets/screenshots/Screenshot%202026-07-24%20172800.png)

</td>
<td width="50%" valign="top">

**AI Daily Summary**

![Daily summary](assets/screenshots/Screenshot%202026-07-24%20173059.png)

</td>
</tr>
</table>

---

## Analytics Dashboard

![Analytics dashboard](assets/screenshots/Screenshot%202026-07-24%20173127.png)

---

## Bilingual Voice Chat Simulation

<table>
<tr>
<td width="50%" valign="top">

**English Interface**

![English voice chat](assets/screenshots/Screenshot%202026-07-24%20173420.png)

</td>
<td width="50%" valign="top">

**Arabic Interface**

![Arabic voice chat](assets/screenshots/Screenshot%202026-07-24%20173544.png)

</td>
</tr>
</table>

---

## Educational Face Recognition Demo

<table>
<tr>
<td width="50%" valign="top">

**Register a Known Person**

![Register a known person](assets/screenshots/Screenshot%202026-07-24%20173640.png)

</td>
<td width="50%" valign="top">

**Recognize a Face**

![Recognize a face](assets/screenshots/Screenshot%202026-07-24%20173717.png)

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

## 📚 About the Challenge

This project was developed for the **Tips Hindawi Challenge – June–July 2026** as part of the **Large Language Models Program** provided through **Edrak for AI**.

---

## 📄 License

This project is shared for educational and portfolio purposes.

---

## 👩‍💻 Author

**Fatma Khalil Mohamed**

GitHub: [fatmakhalilmohamed](https://github.com/fatmakhalilmohamed)
