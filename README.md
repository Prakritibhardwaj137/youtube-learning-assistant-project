# 🎥 YouTube Learning Assistant

An AI-powered learning platform that transforms YouTube videos into interactive study material using **Retrieval-Augmented Generation (RAG)** and **LangChain**.

Instead of watching long videos repeatedly, users can generate summaries, ask context-aware questions, create quizzes, build flashcards, and search transcripts—all from a single interface.

---

## ✨ Features

- 🎬 Extract YouTube transcripts automatically
- 💬 Chat with video content using AI
- 📝 Generate multiple summary formats
- 🎴 Create interactive flashcards
- 🧠 Generate quizzes for self-assessment
- 🔍 Search transcript instantly
- 📊 Transcript analytics dashboard
- 📄 Export study materials as PDF

---

## 🏗 Architecture

```text
YouTube Video
      │
      ▼
Transcript Extraction
      │
      ▼
RecursiveCharacterTextSplitter
      │
      ▼
HuggingFace Embeddings
      │
      ▼
FAISS Vector Store
      │
      ▼
Retriever (LangChain)
      │
      ▼
ChatPromptTemplate
      │
      ▼
Gemini / Together AI / OpenAI
      │
      ▼
AI Response
```

---

## 🛠 Tech Stack

| Category | Technology |
|----------|------------|
| Frontend | Streamlit |
| Language | Python |
| Framework | LangChain |
| Vector Database | FAISS |
| Embeddings | HuggingFace (all-MiniLM-L6-v2) |
| LLMs | Google Gemini • OpenAI • Together AI |
| Transcript | YouTube Transcript API |
| PDF Export | ReportLab |

---

## 📚 AI Pipeline

- Retrieval-Augmented Generation (RAG)
- LangChain LCEL
- RecursiveCharacterTextSplitter
- HuggingFace Embeddings
- FAISS Vector Store
- Context-Aware Retrieval
- Prompt Engineering

---

## 🚀 Getting Started

### Clone Repository

```bash
git clone https://github.com/USERNAME/youtube-learning-assistant-project.git
cd youtube-learning-assistant-project
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment

Create a `.env` file:

```env
GEMINI_API_KEY=your_key
OPENAI_API_KEY=your_key
TOGETHER_AI_KEY=your_key
```

### Run

```bash
streamlit run app.py
```

---

## 📂 Project Structure

```
app.py
rag_pipeline.py
config.py

pages/
services/
vector_db/
utils/
assets/
exports/
history/
```

---

## 💡 Key Highlights

- LangChain-powered RAG pipeline
- Multi-LLM fallback architecture
- FAISS-based semantic retrieval
- Modular service architecture
- Interactive Streamlit interface
- Context-aware AI responses

---

## 🔮 Future Improvements

- Multi-language support
- Video upload support
- User authentication
- Cloud deployment
- Learning progress tracking
- AI-generated mind maps

---

## 📄 License

MIT License

---

Built with ❤️ using **Python**, **LangChain**, **Streamlit**, **FAISS**, **Google Gemini**, and **OpenAI**.
