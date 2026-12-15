# 🎥 AI Video Assistant — Intelligent Video & Meeting Intelligence

**Turn hours of video into minutes of actionable insights.**

An AI-powered video and meeting intelligence platform that transforms long YouTube videos, educational lectures, and recorded meetings into structured, searchable knowledge.

Built with **Python, Streamlit, LangChain, Groq, Whisper, Sarvam AI, and ChromaDB**, the application automates the entire process — from audio extraction and multilingual transcription to intelligent summarization, insight extraction, and context-aware question answering.

Instead of manually watching hours of content, users can quickly understand what was discussed, identify important decisions, extract action items, and ask questions directly about the video.

---

## ✨ Key Features

### 🎬 1. Multi-Source Video & Audio Processing
- Process videos directly from YouTube URLs using `yt-dlp`.
- Upload local video and audio recordings.
- Supports MP4, MKV, MOV, AVI, WEBM, WAV, MP3, M4A, AAC, FLAC, and other common formats.
- Automatically converts audio into 16 kHz mono WAV format.
- Splits long recordings into manageable 10-minute audio chunks.

### 🗣️ 2. Bilingual Speech Recognition
Supports two transcription pipelines based on the selected language:

| Language | Technology | Processing |
|---|---|---|
| English | OpenAI Whisper | Local speech recognition |
| Hinglish | Sarvam AI Saaras v2.5 | Cloud-based transcription and English translation |

- Whisper runs locally using PyTorch.
- Sarvam AI processes Hinglish audio in 25-second segments.
- Produces an English transcript for downstream analysis.

### 🧠 3. Multi-Model LLM Intelligence

Rather than relying on a single LLM for every task, the application uses specialized models for different responsibilities.

| Task | Model | Purpose |
|---|---|---|
| Summarization & Title Generation | `openai/gpt-oss-120b` | Map-Reduce summarization and concise title generation |
| Structured Insight Extraction | `qwen/qwen3.8-27b` | Extract action items, decisions, and open questions |
| RAG-Based Question Answering | `openai/gpt-oss-20b` | Answer questions using retrieved transcript context |

**Generated outputs include:**
- Concise video or meeting title.
- Comprehensive summary.
- Action items and tasks.
- Key decisions.
- Open questions and unresolved topics.

### 📚 4. Retrieval-Augmented Generation (RAG)

Go beyond summaries and interact directly with your video content.

- Converts transcript chunks into vector embeddings using `all-MiniLM-L6-v2`.
- Stores embeddings in persistent ChromaDB collections.
- Retrieves relevant transcript segments for user queries.
- Generates context-aware answers using Groq LLMs.
- Maintains isolated vector collections for individual video sessions.
- Supports lazy re-indexing of previously analyzed videos.

**Example queries:**
- What were the major concepts discussed in this lecture?
- What decisions were made during the meeting?
- Explain the concept of Transformers mentioned in the video.
- What tasks were assigned, and what are their priorities?
- Summarize the discussion about Retrieval-Augmented Generation.

### 💾 5. Persistent Analysis History
- Maintains previously analyzed video sessions.
- Stores analysis results and associated metadata.
- Supports retrieval of previous analyses.
- Reuses stored transcript information for subsequent RAG interactions.
- Extracts video frames and thumbnails for visual identification.

### 🖥️ 6. Interactive Streamlit Interface
- Minimal, matte-dark user interface.
- Video and audio upload support.
- YouTube URL processing.
- Structured analysis results.
- Interactive follow-up question answering.
- Transcript export.
- Analysis history management.

### ⚙️ 7. Command-Line Interface
In addition to the Streamlit application, the project includes a CLI entry point for executing the core video-processing pipeline without the web interface.

---

## 🏗️ System Architecture

The application follows a modular pipeline architecture, separating media processing, transcription, LLM orchestration, vector storage, and retrieval.

```text
       VIDEO / AUDIO INPUT
       ┌──────────────────────┐
       │  YouTube URL         │
       │  Local Video / Audio │
       └──────────┬───────────┘
                  │
                  ▼
       ┌──────────────────────┐
       │   Audio Processing   │
       │  yt-dlp / FFmpeg     │
       │  pydub               │
       └──────────┬───────────┘
                  │
          16 kHz Mono WAV
          Audio Chunking
                  │
                  ▼
       ┌──────────────────────┐
       │   Transcription      │
       │                      │
       │  English → Whisper   │
       │  Hinglish → Sarvam   │
       └──────────┬───────────┘
                  │
                  ▼
       ┌──────────────────────┐
       │  Transcript Chunks   │
       └──────────┬───────────┘
                  │
          ┌───────┼───────────┐
          │       │           │
          ▼       ▼           ▼
      ┌──────┐ ┌───────┐ ┌──────────┐
      │Summar│ │Insight│ │ Embedding│
      │ization││Extract│ │Generation│
      └──┬───┘ └───┬───┘ └────┬─────┘
         │         │          │
         ▼         ▼          ▼
       Summary  Decisions  ChromaDB
                Actions    Vector Store
                Questions     │
                              ▼
                     ┌────────────────┐
                     │  RAG Retrieval  │
                     │  + Groq LLM     │
                     └───────┬────────┘
                             │
                             ▼
                     Context-Aware Q&A

                  ┌──────────────────┐
                  │ Streamlit UI     │
                  │ Analysis History │
                  │ Transcript Export│
                  └──────────────────┘
```

---

## 🔄 How It Works

The complete processing workflow consists of six stages:

**1. Media Ingestion**

The user provides a YouTube URL or uploads a local video/audio recording. The application extracts the audio and normalizes it into a standard format.

**2. Audio Processing**

FFmpeg and pydub handle audio conversion, resampling, and chunking to support long recordings.

**3. Speech-to-Text**

The transcription router selects the appropriate pipeline:
- English: Local OpenAI Whisper model.
- Hinglish: Sarvam AI Saaras API.

**4. Intelligent LLM Processing**

The transcript is processed through specialized LLM chains:
- Map-Reduce for summarization and title generation.
- Structured extraction for action items, decisions, and questions.

**5. Vector Embedding & Storage**

Transcript chunks are converted into semantic embeddings and persisted in ChromaDB for future retrieval.

**6. Interactive RAG**

Users ask questions about the analyzed content. The retriever finds relevant transcript segments, and the LLM generates answers grounded in the retrieved context.

---

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Frontend & UI | Streamlit |
| Programming Language | Python 3.11+ |
| LLM Orchestration | LangChain, LangChain Core, LCEL |
| LLM Inference | Groq API |
| Large Language Models | GPT-OSS 120B, Qwen, GPT-OSS 20B |
| Speech Recognition | OpenAI Whisper, Sarvam AI |
| Deep Learning Framework | PyTorch |
| Embedding Model | Sentence Transformers |
| Vector Database | ChromaDB |
| Audio Processing | FFmpeg, pydub |
| YouTube Extraction | yt-dlp |
| Dependency Management | uv, pip |

---

## 📁 Project Structure

The project follows a modular architecture to separate application presentation, business logic, AI processing, and media utilities.

```text
AI-Video-Assistant/
│
├── app.py
│   └── Streamlit application and user interface
│
├── main.py
│   └── Core pipeline orchestration and CLI entry point
│
├── core/
│   ├── __init__.py
│   ├── transcriber.py
│   │   └── Whisper and Sarvam transcription routing
│   │
│   ├── summarizer.py
│   │   └── Map-Reduce summarization and title generation
│   │
│   ├── extractor.py
│   │   └── Action items, decisions, and questions extraction
│   │
│   ├── vector_store.py
│   │   └── Embedding generation and ChromaDB management
│   │
│   └── rag_engine.py
│       └── Context retrieval and question answering
│
├── utils/
│   ├── __init__.py
│   └── audio_processor.py
│       └── Media downloading, conversion, and chunking
│
├── vector_db/
│   └── Persistent ChromaDB storage
│
├── .streamlit/
│   └── config.toml
│       └── Streamlit theme and application configuration
│
├── .env
│   └── Local environment variables (not committed)
│
├── .env.example
│   └── Environment variable template (recommended)
│
├── .gitignore
│
├── pyproject.toml
│   └── Project metadata and uv dependencies
│
├── requirements.txt
│   └── Pip-compatible dependencies
│
├── uv.lock
│   └── Locked dependency versions
│
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

Before running the application, make sure you have:

- Python 3.11 or higher.
- FFmpeg installed and available in your system PATH.
- Git.
- A Groq API key.
- A Sarvam AI API key (required only for Hinglish transcription).

### 1. Clone the Repository

```bash
git clone <your-repository-url>

cd AI-Video-Assistant
```

### 2. Install Dependencies

**Option A: Using uv (Recommended)**

```bash
uv sync
```

Activate the virtual environment if needed:

Windows:
```bash
.venv\Scripts\activate
```

Linux / macOS:
```bash
source .venv/bin/activate
```

**Option B: Using pip**

```bash
python -m venv .venv
```

Activate the environment:

Windows:
```bash
.venv\Scripts\activate
```

Linux / macOS:
```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Install FFmpeg

**Windows**
```bash
winget install Gyan.FFmpeg
```

**macOS**
```bash
brew install ffmpeg
```

**Ubuntu / Debian**
```bash
sudo apt install ffmpeg
```

Verify installation:

```bash
ffmpeg -version
```

### 4. Configure Environment Variables

Create a `.env` file in the project root.

```env
# Required: Groq API
GROQ_API_KEY=your_groq_api_key

# Whisper configuration
WHISPER_MODEL=small

# Required only for Hinglish transcription
SARVAM_API_KEY=your_sarvam_api_key
SARVAM_STT_MODEL=saaras:v2.5

# Optional: LLM model overrides
GROQ_SUMMARIZER_MODEL=openai/gpt-oss-120b
GROQ_EXTRACTOR_MODEL=qwen/qwen3.8-27b
GROQ_RAG_MODEL=openai/gpt-oss-20b
```

**API References:**

- Groq: https://console.groq.com/
- Sarvam AI: https://dashboard.sarvam.ai/

Keep your API keys private. Never commit your `.env` file to GitHub.

### 5. Run the Application

**Streamlit Web Application**

```bash
streamlit run app.py
```

**Command-Line Interface**

```bash
python main.py
```

---

## 📸 Application Preview

Add actual screenshots of your running application here.

Recommended screenshots:

1. Main dashboard and media upload interface.
2. Video analysis and generated summary.
3. Action items and key decisions.
4. RAG chat interface showing a question and grounded answer.
5. Analysis history.

Example structure:

```markdown
## Application Preview

![Dashboard](assets/dashboard.png)

![Analysis Results](assets/analysis.png)

![RAG Chat](assets/rag-chat.png)
```

---

## 🧩 Engineering Highlights

This project demonstrates practical implementation of several important concepts in modern AI application development:

- **Modular AI Pipeline:** Independent components for transcription, summarization, extraction, and retrieval.
- **Map-Reduce Summarization:** Handles long transcripts by processing smaller chunks before combining their summaries.
- **Multi-Model Orchestration:** Uses different LLMs for different tasks instead of relying on one general-purpose model.
- **Multilingual Transcription:** Integrates local and cloud-based speech recognition systems.
- **Semantic Search:** Uses dense vector embeddings to retrieve contextually relevant transcript segments.
- **Persistent Vector Storage:** Maintains reusable knowledge across application sessions.
- **Context-Grounded Q&A:** Uses retrieved transcript information to answer follow-up questions.

---

## 🔮 Future Enhancements

Potential improvements planned for future versions:

- [ ] Support additional languages and regional dialects.
- [ ] Add speaker diarization and speaker identification.
- [ ] Implement timestamp-based transcript navigation.
- [ ] Generate downloadable PDF and DOCX meeting reports.
- [ ] Add video frame understanding using Vision-Language Models.
- [ ] Introduce a more advanced hybrid retrieval pipeline.
- [ ] Add source references and timestamps to RAG answers.
- [ ] Support real-time meeting transcription and analysis.
- [ ] Add authentication and multi-user workspaces.

---

## 👨‍💻 Author

**Sandesh Vairagar**

Computer Engineering Student | AI & Generative AI Enthusiast

Interested in building practical AI systems using LLMs, RAG, Deep Learning, and intelligent agent-based architectures.

- GitHub: [Your GitHub Profile](https://github.com/your-username)
- LinkedIn: [Your LinkedIn Profile](https://linkedin.com/in/your-profile)

---

⭐ If you find this project useful, consider giving it a star!
