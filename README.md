# YouLearn AI - Intelligent YouTube Learning Assistant

![Python Version](https://img.shields.io/badge/Python-3.12%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Production%20Ready-brightgreen)

A production-grade SaaS application that transforms YouTube videos into interactive learning experiences using AI. Extract transcripts, ask questions, generate summaries, create quizzes, and build flashcards—all powered by Google Gemini 2.5 Flash.

## 🎯 Features

### Core Capabilities
- **🎬 Transcript Extraction** - Automatically fetch and process YouTube transcripts
- **💬 AI-Powered Q&A** - Ask questions and get answers based only on video content
- **📝 Multi-Type Summaries** - Generate 6 different summary styles (short, detailed, bullet, exam, interview, revision)
- **🧠 Quiz Generation** - Create multiple choice, true/false, and fill-in-the-blank questions
- **🎴 Flashcard Creation** - Generate study flashcards automatically
- **🔍 Transcript Search** - Find specific information with keyword/phrase search
- **📊 Analytics Dashboard** - Visualize transcript statistics and insights
- **📄 PDF Export** - Export summaries, quizzes, and flashcards as professional PDFs

### Technical Features
- **RAG Pipeline** - Retrieval-Augmented Generation for accurate context-aware responses
- **Vector Database** - FAISS-based embeddings for efficient similarity search
- **Session Management** - Persistent state management across pages
- **Responsive UI** - Modern SaaS-style interface with gradient headers and smooth animations
- **Error Handling** - Graceful error handling for all edge cases
- **Logging** - Comprehensive logging to console and file
- **Type Hints** - Full type hints for better code quality

## 🛠️ Technology Stack

| Component | Technology |
|-----------|-----------|
| **Frontend** | Streamlit 1.40+ |
| **LLM** | Google Gemini 2.5 Flash |
| **RAG Framework** | LangChain |
| **Vector DB** | FAISS |
| **Embeddings** | Sentence Transformers (all-MiniLM-L6-v2) |
| **Transcript API** | YouTube Transcript API |
| **PDF Export** | ReportLab |
| **Visualization** | Plotly |
| **Backend** | Python 3.12+ |

## 📦 Installation

### Prerequisites
- Python 3.12 or higher
- pip package manager
- Google Gemini API key

### Step 1: Clone/Setup
```bash
# Navigate to project directory
cd YouLearn-AI

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment
```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your Google Gemini API key
# GEMINI_API_KEY=your_api_key_here
```

### Step 4: Run Application
```bash
streamlit run app.py
```

The application will open at `http://localhost:8501`

## 🚀 Usage Guide

### Getting Started
1. **Visit Dashboard** → Paste a YouTube URL and fetch the transcript
2. **Chat with Video** → Ask questions about the content
3. **Generate Content** → Create summaries, quizzes, and flashcards
4. **Search & Analyze** → Search the transcript and view analytics
5. **Export** → Download your learning materials as PDFs

### Example Workflows

#### Workflow 1: Quick Learning
```
1. Dashboard: Paste YouTube link → Fetch transcript
2. Summary: Generate detailed summary
3. Chat: Ask clarifying questions
4. Export: Save summary as PDF
```

#### Workflow 2: Deep Study
```
1. Dashboard: Fetch transcript
2. Quiz: Generate 20 hard-level MCQs
3. Flashcards: Generate 30 study cards
4. Search: Find specific topics
5. Analytics: Review learning metrics
```

#### Workflow 3: Content Review
```
1. Dashboard: Load video
2. Chat: Ask multiple questions
3. Summary: Generate exam notes
4. Flashcards: Create flashcards
5. Export: Package all materials
```

## 🏗️ Project Architecture

### Folder Structure
```
YouLearn-AI/
├── app.py                          # Main Streamlit application
├── config.py                       # Configuration & environment variables
├── rag_pipeline.py                 # RAG pipeline core logic
├── requirements.txt                # Python dependencies
├── README.md                       # This file
├── .env.example                    # Environment variables template
├── pages/                          # Streamlit pages
│   ├── 1_📊_Dashboard.py          # Transcript fetch & video info
│   ├── 2_💬_Chat_with_Video.py    # Q&A interface
│   ├── 3_📝_Summary.py             # Summary generation
│   ├── 4_🧠_Quiz.py               # Quiz creation & taking
│   ├── 5_🎴_Flashcards.py         # Flashcard review
│   ├── 6_🔍_Search.py             # Transcript search
│   └── 7_📊_Analytics.py           # Statistics & charts
├── services/                       # Business logic services
│   ├── transcript.py              # YouTube extraction
│   ├── gemini.py                  # LLM wrapper
│   ├── summary_generator.py       # Summary generation
│   ├── quiz_generator.py          # Quiz creation
│   ├── flashcard_generator.py     # Flashcard generation
│   └── search.py                  # Transcript search
├── utils/                          # Utility modules
│   ├── logger.py                  # Logging setup
│   ├── validators.py              # Input validation
│   └── export.py                  # PDF export
├── vector_db/                      # Vector database
│   └── faiss_manager.py           # FAISS operations
├── data/                           # Cached transcripts
├── exports/                        # Generated PDFs
├── history/                        # Chat histories
└── assets/                         # Images & icons
```

### Data Flow Architecture

```
YouTube URL
    ↓
Transcript Extraction (youtube-transcript-api)
    ↓
Text Cleaning & Chunking
    ↓
Embedding Generation (Sentence Transformers)
    ↓
FAISS Indexing
    ↓
RAG Pipeline Ready
    ├→ Chat: Query → Retrieve → Generate → Answer
    ├→ Summary: Template + Context → Generate
    ├→ Quiz: Template → Generate Questions
    ├→ Flashcards: Template → Generate Pairs
    └→ Search: Keyword → Match → Return
```

## 🔐 Configuration

### Environment Variables
```env
# Required
GEMINI_API_KEY=your_key_here

# Optional (defaults provided)
GEMINI_MODEL_NAME=gemini-2.5-flash
RAG_CHUNK_SIZE=1000
RAG_CHUNK_OVERLAP=200
RAG_TOP_K=5
DEFAULT_TEMPERATURE=0.7
MAX_OUTPUT_TOKENS=2048
LOG_LEVEL=INFO
```

### Advanced Settings
Available in the sidebar under "Advanced Settings":
- Chunk Size & Overlap customization
- Top K retrieval adjustment
- Temperature control
- Model selection

## 🎯 Features in Detail

### RAG Pipeline
The application uses a sophisticated Retrieval-Augmented Generation pipeline:

1. **Chunking** - Splits transcript into overlapping chunks while preserving sentence boundaries
2. **Embedding** - Converts chunks to vector embeddings using Sentence Transformers
3. **Indexing** - Builds FAISS index for fast similarity search
4. **Retrieval** - Finds most relevant chunks for queries
5. **Generation** - Uses Gemini with retrieved context to generate accurate responses

### Summary Types
- **Short** - 2-3 paragraph concise summary
- **Detailed** - Comprehensive multi-paragraph summary
- **Bullet** - Key points in bullet format
- **Exam Notes** - Study-ready exam preparation notes
- **Interview Notes** - Professional interview preparation
- **Revision Notes** - Condensed revision material

### Quiz Types
- **Multiple Choice** - 4-option questions with difficulty levels
- **True/False** - Binary questions from content
- **Fill in Blanks** - Complete-the-sentence questions

### Export Formats
- PDF (summaries, quizzes, flashcards)
- JSON (chat history, flashcards)
- TXT (transcripts)
- Markdown (formatted transcripts)

## 📊 Analytics Features

The analytics dashboard provides:
- Word frequency analysis
- Sentence length distribution
- Punctuation usage statistics
- Text complexity scoring
- Estimated reading/learning time
- Content segmentation visualization

## 🛡️ Error Handling

The application gracefully handles:
- Invalid YouTube URLs
- Private/deleted videos
- Missing transcripts
- API quota limits
- Network errors
- Empty content
- Invalid input

Error messages are user-friendly and actionable.

## 🚦 Quality Assurance

### Type Safety
- Full type hints throughout codebase
- Python 3.12+ compatible

### Logging
- Structured logging to console and file
- Rotating file handler (5MB per file, 5 backups)
- Debug-level file logging, user-level console logging

### Code Quality
- Clean architecture principles
- SOLID design principles
- Reusable components
- No code duplication
- Professional docstrings

### Testing Recommendations

Before deploying, verify:
1. **Transcript Extraction** - Test with public YouTube video
2. **RAG Pipeline** - Verify chunking, embedding, and retrieval
3. **Q&A** - Ask questions answerable from content
4. **Summaries** - Check all 6 types generate correctly
5. **Quizzes** - Verify all 3 question types work
6. **Export** - PDF generation for all types
7. **UI/UX** - Test on different screen sizes

## 📈 Performance Optimization

- Embeddings cached after first generation
- FAISS indices saved to disk for reuse
- Session state management reduces recomputation
- Efficient chunking strategy preserves context

## 🔄 Future Enhancements

Potential features for v2.0:
- **Multi-language support** for non-English videos
- **Video transcription** for videos without transcripts
- **Collaborative learning** with shared notes
- **Spaced repetition** for flashcards
- **Quiz scoring analytics** with performance tracking
- **Custom AI models** support
- **Real-time transcription** from video upload
- **Mobile app** version
- **Dark mode** UI theme
- **Advanced audio processing** for better accuracy
- **Topic-specific flashcards** generation
- **Interactive mind maps** visualization
- **Integration with learning platforms** (Canvas, Blackboard, etc.)

## 🐛 Troubleshooting

### Issue: "No transcript available"
- Video might be private or unavailable
- Try a different public video
- Check internet connection

### Issue: "API quota exceeded"
- Wait a few hours for quota reset
- Check your Google API billing
- Verify API is enabled in Google Cloud Console

### Issue: Slow response times
- Reduce chunk overlap to process faster
- Use smaller chunk sizes
- Reduce top_k retrieval count

### Issue: Poor answer quality
- Increase chunk size to capture more context
- Adjust temperature lower (0.3-0.5) for more focused answers
- Try simpler/clearer questions

## 📄 License

MIT License - Feel free to use in your projects

## 👨‍💻 Development

### Code Style
- PEP 8 compliant
- Type hints required
- Docstrings on all functions
- Max line length: 100 characters

### Contributing
1. Fork the repository
2. Create feature branch
3. Make changes with proper type hints
4. Test thoroughly
5. Submit pull request

## 📞 Support & Feedback

For issues or suggestions:
- Check existing error messages (they're descriptive)
- Review logs in `youlearn_ai.log`
- Verify .env configuration
- Test with different YouTube videos

## 🎓 Learning Resources

- [Streamlit Documentation](https://docs.streamlit.io)
- [LangChain Documentation](https://python.langchain.com)
- [Google Gemini API](https://ai.google.dev)
- [FAISS Documentation](https://faiss.ai)
- [Sentence Transformers](https://www.sbert.net)

## 🏆 Production Checklist

Before deploying to production:
- [ ] Set secure GEMINI_API_KEY in environment
- [ ] Configure proper logging
- [ ] Test with 10+ different YouTube videos
- [ ] Verify all export formats work
- [ ] Monitor API usage and costs
- [ ] Set up error monitoring
- [ ] Configure backup for vector indices
- [ ] Document deployment procedures
- [ ] Set up usage analytics
- [ ] Plan for scale and optimization

## 📊 Project Statistics

- **Total Python Files**: 18
- **Lines of Code**: ~2500+
- **API Integrations**: 3 (YouTube, Google Gemini, HuggingFace)
- **Database**: FAISS Vector DB
- **Frontend Pages**: 7 interactive Streamlit pages
- **Export Formats**: 4 (PDF, JSON, TXT, MD)
- **Summary Types**: 6
- **Quiz Types**: 3
- **Supported Operations**: 15+

## 🌟 Why YouLearn AI?

✅ **Accurate** - Answers only from video content, never hallucinate  
✅ **Efficient** - Learn faster with AI-powered summaries & quizzes  
✅ **Beautiful** - Professional SaaS UI with modern design  
✅ **Flexible** - Multiple formats and export options  
✅ **Reliable** - Comprehensive error handling & logging  
✅ **Scalable** - Production-ready architecture  
✅ **Open Source** - Full transparency and customizable  

---

Built with ❤️ using Streamlit, LangChain, and Google Gemini AI

**Version**: 1.0.0  
**Last Updated**: 2024  
**Status**: Production Ready ✅
