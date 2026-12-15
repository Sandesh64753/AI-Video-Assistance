# AI Video Assistance

An AI-powered video and meeting assistant built with Streamlit that turns long YouTube videos, lectures, and local `.mp4` recordings into actionable notes. It automatically extracts and chunks audio, transcribes speech in **English** (local OpenAI Whisper) or **Hinglish** (Sarvam AI), and runs a multi-model Groq LLM pipeline to generate a concise title, Map-Reduce summary, action items, key decisions, and open questions—complete with a ChromaDB RAG chat interface for grounded follow-up Q&A.

---

## Highlights

- **Multi-Source Media Ingestion:** Accepts YouTube URLs (via `yt-dlp`) and local video/audio uploads (`.mp4`, `.mkv`, `.mov`, `.avi`, `.webm`, `.flv`, `.wmv`, `.wav`, `.mp3`, `.m4a`, `.aac`, `.ogg`, `.flac`), normalized to 16 kHz mono WAV and chunked with `pydub` + `ffmpeg`.
- **Bilingual Speech-to-Text Routing:**
  - **English:** Transcribed locally using OpenAI `whisper` (`small` by default, configurable via `WHISPER_MODEL`).
  - **Hinglish:** Sliced into 25-second segments and transcribed/translated to English via Sarvam AI (`saaras:v2.5`).
- **Task-Specific Multi-Model LLM Pipeline (LangChain LCEL + Groq):**
  - **Summarization & Title Generation** (`core/summarizer.py`): Map-Reduce summarization over transcript chunks using `openai/gpt-oss-120b`.
  - **Structured Insight Extraction** (`core/extractor.py`): Extracts Action Items, Key Decisions, and Open Questions using `qwen/qwen3.8-27b`.
  - **Grounded Follow-Up Q&A** (`core/rag_engine.py`): Retrieval-Augmented Generation using `openai/gpt-oss-20b`.
- **Local Vector Store & Persistent History:** Embeds transcript chunks with `sentence-transformers` (`all-MiniLM-L6-v2`) into isolated `Chroma` collections (`vector_db/`), with persistent analysis history, video frame/thumbnail extraction, and lazy RAG re-indexing across sessions.
- **Minimal Dark-Theme UI & CLI:** Clean matte-dark Streamlit interface (`app.py`) with inline follow-up Q&A and transcript export, plus an interactive CLI (`main.py`).

---

## Architecture

```text
YouTube URL / Local Media (.mp4, .wav, ...)
        │
        ▼
utils/audio_processor.py   ──► FFmpeg / pydub (16 kHz mono WAV, 10-min chunks)
        │
        ▼
core/transcriber.py        ──► English: Local Whisper | Hinglish: Sarvam AI
        │
        ├──► core/summarizer.py   (Map-Reduce Summary & Title — openai/gpt-oss-120b)
        ├──► core/extractor.py    (Action Items, Decisions, Questions — qwen/qwen3.8-27b)
        └──► core/vector_store.py (ChromaDB + all-MiniLM-L6-v2)
                  │
                  ▼
             core/rag_engine.py   (Follow-up Q&A — openai/gpt-oss-20b)
```

---

## Project Structure

```text
├── app.py                     # Streamlit web UI (minimal dark theme, history, Q&A)
├── main.py                    # Core orchestration pipeline & CLI entry point
├── core/
│   ├── transcriber.py         # Whisper (English) & Sarvam AI (Hinglish) STT router
│   ├── summarizer.py          # Map-Reduce LCEL chains for summary & title
│   ├── extractor.py           # LCEL chains for action items, decisions & questions
│   ├── vector_store.py        # HuggingFace embeddings & ChromaDB persistence
│   └── rag_engine.py          # RAG retriever & Q&A chain
├── utils/
│   └── audio_processor.py     # yt-dlp downloader, FFmpeg/pydub WAV converter & chunker
├── .streamlit/
│   └── config.toml            # Dark theme & upload size configuration
├── pyproject.toml             # Project metadata & dependencies (uv)
├── requirements.txt           # Pip-compatible dependency list
└── uv.lock                    # Locked dependency graph
```

---

## Tech Stack

| Layer | Technologies |
| --- | --- |
| **Frontend** | Streamlit |
| **LLM Orchestration** | LangChain (`langchain-core`, `langchain-groq`, LCEL) |
| **LLM Inference** | Groq API (`openai/gpt-oss-120b`, `qwen/qwen3.8-27b`, `openai/gpt-oss-20b`) |
| **Speech-to-Text** | OpenAI Whisper (local PyTorch), Sarvam AI (`saaras:v2.5`) |
| **Embeddings & Vector DB** | `sentence-transformers` (`all-MiniLM-L6-v2`), ChromaDB |
| **Media Processing** | `yt-dlp`, `pydub`, `ffmpeg` |
| **Dependency Management** | `uv`, `pyproject.toml`, `requirements.txt` |

---

## Getting Started (Local Setup)

### 1. Prerequisites
- **Python 3.11+**
- **FFmpeg** installed and available on your system `PATH`
  - Windows: `winget install Gyan.FFmpeg`
  - macOS: `brew install ffmpeg`
  - Linux (Ubuntu/Debian): `sudo apt install ffmpeg`

### 2. Clone & Install Dependencies
```bash
git clone <your-repo-url>
cd "Ai Video Assistance"
```

Using **uv** (recommended):
```bash
uv sync
```

Or using **pip**:
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the project root:
```env
GROQ_API_KEY="your_groq_api_key"
WHISPER_MODEL=small

# Required only if using Hinglish transcription
SARVAM_API_KEY="your_sarvam_api_key"
SARVAM_STT_MODEL=saaras:v2.5

# Optional Groq model overrides
# GROQ_SUMMARIZER_MODEL=openai/gpt-oss-120b
# GROQ_EXTRACTOR_MODEL=qwen/qwen3.8-27b
# GROQ_RAG_MODEL=openai/gpt-oss-20b
```

### 4. Run the Application

**Web UI (Streamlit):**
```bash
streamlit run app.py
```

**CLI Mode:**
```bash
python main.py
```
