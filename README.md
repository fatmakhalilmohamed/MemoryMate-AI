# 🚀 [Tips Hindawi](https://www.tipshindawi.com/) Challenge (June–July) 2026

> 🏆 This repository is my official submission for the [**Tips Hindawi**](https://www.tipshindawi.com/) **Challenge (June–July 2026)**.

## 👤 Participant

| Field | Value |
|---|---|
| **Full Name** | Fatma Khalil Mohamed |
| **Project Name** | MemoryMate AI |
| **GitHub Username** | [fatmakhalilmohamed](https://github.com/fatmakhalilmohamed) |
| **Challenge Batch** | June–July 2026 |
| **Training Program** | Large Language Models (LLMs) Program |
| **Organization** | [**Edrak for AI**](https://edrak4ai.com/en) |

---

# 📖 Project Overview

**MemoryMate AI** is a bilingual, AI-assisted daily memory-support application built with **Streamlit**. It helps users and caregivers organize medicines, appointments, daily routines, reminders, uploaded medical documents, and daily progress in one accessible interface.

The application combines persistent **SQLite** data, **LangChain**, structured LLM outputs, **Sentence Transformers**, and **FAISS-based Retrieval-Augmented Generation (RAG)**. It can answer questions using stored patient information and uploaded PDF documents, generate daily summaries, simulate spoken responses, and demonstrate educational face similarity.

> ⚠️ **Important:** MemoryMate AI is an educational support project. It does not diagnose diseases, prescribe medication, change dosages, replace a healthcare professional, or provide emergency medical services.

---

# ✨ Features

- 🏠 **Patient dashboard** with profile details, adherence statistics, medicines, tasks, and the next appointment.
- 💊 **Medicine management** with schedules, taken/pending status, deletion confirmation, and daily reset.
- 📅 **Appointment management** with date, time, location, and status tracking.
- 📋 **Daily routine tracking** with completed/pending states and undo support.
- 💬 **Bilingual AI chat** in English and Arabic using grounded patient, routine, appointment, and document data.
- 📄 **PDF upload and RAG indexing** using Sentence Transformers and FAISS.
- 📊 **AI-generated daily summary** with priorities and recommendations.
- 🔔 **Notification center** for medicines, routines, and appointments, including browser sound support.
- 📈 **Analytics dashboard** showing compliance, pending actions, questions, and indexed documents.
- 🎙️ **Voice chat simulation** with text-to-speech playback of AI responses.
- 🙂 **Educational face-similarity demo** for registering and recognizing known people.
- 🌐 **English/Arabic interface** with right-to-left layout support.
- 🧾 **Structured JSON output** using Pydantic models for safer and more predictable AI responses.
- 💾 **SQLite persistence** so application data remains available after restarting the app.

---

# 🛠️ Technologies Used

| Category | Technologies |
|---|---|
| **Frontend / App Framework** | Streamlit |
| **Programming Language** | Python |
| **Database** | SQLite |
| **LLM Orchestration** | LangChain, LCEL |
| **Structured Output** | Pydantic |
| **RAG Pipeline** | Sentence Transformers, FAISS |
| **Document Processing** | PDF text extraction and chunking |
| **AI Model Integration** | Hugging Face models / local model support |
| **Voice** | Text-to-speech simulation |
| **Computer Vision** | Educational face-similarity processing |
| **Data Visualization** | Streamlit charts and tables |
| **Version Control** | Git and GitHub |

---

# 🧠 AI Concepts Implemented

- **Retrieval-Augmented Generation (RAG):** retrieves relevant content from uploaded PDFs before generating an answer.
- **Embeddings:** converts text chunks into numerical vectors using Sentence Transformers.
- **Vector Search:** FAISS finds the most relevant stored document chunks.
- **Prompt Engineering:** combines patient data and retrieved context into controlled prompts.
- **Output Parsing:** Pydantic validates and parses the model response into a structured format.
- **LangChain LCEL:** organizes model, prompt, retrieval, and parsing steps into reusable chains.
- **Grounded Responses:** answers are based on SQLite records and uploaded documents instead of unsupported guesses.
- **Bilingual Interaction:** supports English and Arabic questions, responses, and interface labels.
- **LoRA Fine-Tuning Workflow:** includes a Kaggle-oriented fine-tuning workflow for adapting a language model efficiently.

---

# 📁 Project Structure

```text
MemoryMateAI/
├── app.py
├── database.py
├── localization.py
├── requirements.txt
├── .env.example
├── pages/
│   ├── home.py
│   ├── medicines.py
│   ├── appointments.py
│   ├── routine.py
│   ├── chat.py
│   ├── upload.py
│   ├── summary.py
│   ├── notifications.py
│   ├── analytics.py
│   ├── voice.py
│   ├── faces.py
│   └── about.py
├── services/
├── utils/
├── data/
├── assets/
│   └── screenshots/
└── README.md
```

> The exact folders may vary slightly depending on the final repository version.

---

# ⚙️ Installation

## 1. Clone the repository

```bash
git clone https://github.com/fatmakhalilmohamed/MemoryMateAI.git
cd MemoryMateAI
```

## 2. Create a virtual environment

### Windows

```bash
py -m venv .venv
.venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 3. Install the required packages

```bash
pip install -r requirements.txt
```

## 4. Configure environment variables

Create a `.env` file in the project root and add the API keys or model settings required by your implementation.

```env
HUGGINGFACEHUB_API_TOKEN=your_token_here
```

Do not upload private API keys to GitHub. Keep `.env` inside `.gitignore`.

## 5. Run the Streamlit application

```bash
streamlit run app.py
```

Then open the local URL shown in the terminal, usually:

```text
http://localhost:8501
```

---

# 🚀 Usage

1. Open the **Home** page to review the patient profile and today's status.
2. Use **Medicines** to mark a medicine as taken or undo the action.
3. Use **Appointments** to review upcoming medical visits.
4. Use **Daily Routine** to complete daily tasks.
5. Ask questions through **AI Chat**, such as:
   - `What medicine should I take next?`
   - `What should I do now?`
   - `When is my next appointment?`
6. Upload a PDF in **Upload Documents** to add it to the FAISS knowledge base.
7. Open **Daily Summary** to generate a grounded AI summary and recommendations.
8. Review reminders in **Notifications** and enable sound when needed.
9. Open **Analytics** to monitor adherence and pending actions.
10. Use **Voice Chat Simulation** to listen to the generated answer.
11. Use **Face Recognition** only as an educational visual-similarity demonstration.

---

# 📸 Demo

## Home Dashboard

<p align="center">
  <img src="assets/screenshots/home-overview.png" alt="MemoryMate AI home dashboard" width="95%">
</p>

## Daily Support Modules

| Medicines | Appointments |
|---|---|
| <img src="assets/screenshots/medicines.png" alt="Medicines page" width="100%"> | <img src="assets/screenshots/appointments.png" alt="Appointments page" width="100%"> |

| Daily Routine | Notifications |
|---|---|
| <img src="assets/screenshots/daily-routine.png" alt="Daily routine page" width="100%"> | <img src="assets/screenshots/notifications.png" alt="Notifications page" width="100%"> |

## Bilingual AI Chat

| English Interface | Arabic Interface |
|---|---|
| <img src="assets/screenshots/ai-chat-en.png" alt="AI Chat in English" width="100%"> | <img src="assets/screenshots/ai-chat-ar.png" alt="AI Chat in Arabic" width="100%"> |

## Document RAG and Daily Summary

| Upload and Index PDF Documents | AI Daily Summary |
|---|---|
| <img src="assets/screenshots/upload-documents.png" alt="Upload documents page" width="100%"> | <img src="assets/screenshots/daily-summary.png" alt="Daily summary page" width="100%"> |

## Analytics

<p align="center">
  <img src="assets/screenshots/analytics.png" alt="MemoryMate AI analytics dashboard" width="95%">
</p>

## Bilingual Voice Chat Simulation

| English Interface | Arabic Interface |
|---|---|
| <img src="assets/screenshots/voice-chat-en.png" alt="Voice chat in English" width="100%"> | <img src="assets/screenshots/voice-chat-ar.png" alt="Voice chat in Arabic" width="100%"> |

## Educational Face Similarity

| Register a Known Person | Recognize a Face |
|---|---|
| <img src="assets/screenshots/face-recognition-register.png" alt="Register known person" width="100%"> | <img src="assets/screenshots/face-recognition-recognize.png" alt="Recognize a face" width="100%"> |

## About the Project

<p align="center">
  <img src="assets/screenshots/about.png" alt="About MemoryMate AI" width="95%">
</p>

---

# 📈 Results

MemoryMate AI demonstrates an end-to-end educational AI application that combines:

- A complete bilingual Streamlit interface.
- Persistent patient, medicine, routine, appointment, and notification data.
- Grounded question answering from SQLite and uploaded PDF documents.
- FAISS semantic retrieval with Sentence Transformer embeddings.
- Structured and validated AI output.
- Daily adherence summaries, priorities, and recommendations.
- Voice playback, analytics, notifications, and visual-similarity features.

The final result is a practical prototype that shows how LLMs can be integrated responsibly into a real-world support workflow while keeping important medical limitations visible to the user.

---

# 🔒 Safety and Privacy Notes

- The project is intended for **education and demonstration only**.
- It must not be used as a replacement for professional medical advice.
- Users should not upload confidential medical data to a public deployment.
- API keys and secrets must never be committed to GitHub.
- Face similarity must not be used for security, identity verification, or medical decisions.
- A production version would require authentication, encryption, access control, consent management, and formal security testing.

---

# 🔮 Future Improvements

- Add secure user authentication and separate caregiver/patient accounts.
- Encrypt sensitive information stored in SQLite.
- Add real speech-to-text input instead of text-only voice simulation.
- Support OCR for scanned prescriptions and medical documents.
- Add push notifications, email reminders, or mobile integration.
- Add calendar synchronization for appointments.
- Improve document citations by showing the exact PDF page used in each answer.
- Add automated tests for database, RAG, and structured-output workflows.
- Deploy the application securely using Streamlit Community Cloud or another cloud platform.
- Evaluate the AI pipeline with retrieval and answer-quality metrics.

---

# 📚 About the Challenge

This project was developed as part of the [**Tips Hindawi**](https://www.tipshindawi.com/) **Challenge (June–July 2026)**.

[Tips Hindawi](https://www.tipshindawi.com/) is the internships department of [**Edrak for AI**](https://edrak4ai.com/en). The challenge encourages participants to build real-world projects, apply practical skills, and showcase their work through GitHub.

For more information about the challenge, training programs, and upcoming batches, visit the official [Tips Hindawi](https://www.tipshindawi.com/) website.

---

# 👩‍💻 Author

**Fatma Khalil Mohamed**  
GitHub: [@fatmakhalilmohamed](https://github.com/fatmakhalilmohamed)

---

# 📄 License

This project is shared for educational and portfolio purposes.
