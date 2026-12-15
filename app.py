import base64
import hashlib
import html
import json
import os
import shutil
import subprocess
import urllib.parse
import urllib.request
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from main import run_pipeline
from core.rag_engine import ask_question, build_rag_chain

load_dotenv()

DATA_DIR = "downloades"
UPLOAD_DIR = os.path.join(DATA_DIR, "uploads")
COVER_DIR = os.path.join(DATA_DIR, "covers")
HISTORY_FILE = os.path.join(DATA_DIR, "history.json")
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(COVER_DIR, exist_ok=True)

VIDEO_TYPES = ["mp4", "mkv", "mov", "avi", "webm"]
AUDIO_TYPES = ["mp3", "wav", "m4a"]
BROWSER_VIDEO = {"mp4", "webm", "mov"}
AVATARS = {"user": ":material/person:", "assistant": ":material/smart_display:"}

st.set_page_config(
    page_title="Video Assistant",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Theme ─────────────────────────────────────────────────────────────────────
st.markdown(
    """
<style>
:root {
    --bg: #0B0B0C; --surface: #141416; --surface-2: #1B1B1E; --border: #29292D;
    --text: #EDEBE8; --muted: #928E89; --orange: #E5762B; --orange-hover: #CC6520;
}
.stApp { background: var(--bg); color: var(--text); }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 980px; padding-top: 3rem; padding-bottom: 4rem; }
section[data-testid="stSidebar"] { background: #101012; border-right: 1px solid var(--border); }

.brand { display: flex; align-items: center; gap: .65rem; margin-bottom: 1.2rem; }
.brand-mark {
    width: 34px; height: 34px; border-radius: 9px; background: var(--orange);
    display: flex; align-items: center; justify-content: center;
    color: #0B0B0C; font-size: .85rem;
}
.brand-name { font-size: 1.05rem; font-weight: 600; color: var(--text); }

.stat {
    background: var(--surface); border: 1px solid var(--border); border-radius: 10px;
    padding: .8rem 1rem; margin: .8rem 0 1.2rem;
}
.stat-number { font-size: 1.7rem; font-weight: 600; color: var(--orange); line-height: 1.1; }
.stat-text { font-size: .8rem; color: var(--muted); }

.label {
    font-size: .72rem; font-weight: 600; letter-spacing: .09em;
    text-transform: uppercase; color: var(--muted); margin: .2rem 0 .6rem;
}
.hero h1 { color: var(--text) !important; font-size: 2.1rem; font-weight: 650; letter-spacing: -.025em; padding: 0; margin: 0 0 .4rem; }
.hero h1 em { color: var(--orange); font-style: normal; }
.hero p { color: var(--muted); margin-bottom: 1.8rem; }

.cover {
    width: 100%; aspect-ratio: 16 / 9; object-fit: cover; display: block;
    border-radius: 12px; border: 1px solid var(--border); background: var(--surface);
}
.cover-empty {
    display: flex; align-items: center; justify-content: center;
    color: var(--orange); font-size: 2rem;
}
.cover-small { border-radius: 6px; }
.cover-small.cover-empty { font-size: .9rem; }
.media-title { font-size: 1.3rem; font-weight: 600; line-height: 1.35; margin-bottom: .5rem; }
.media-meta { font-size: .85rem; color: var(--muted); overflow-wrap: anywhere; }
.pill {
    display: inline-block; font-size: .72rem; color: var(--orange);
    border: 1px solid #5A3418; background: #1F150E;
    border-radius: 999px; padding: .12rem .65rem; margin-bottom: .7rem;
}

/* Buttons */
.stButton button, .stDownloadButton button {
    border-radius: 8px; border: 1px solid var(--border);
    background: var(--surface); color: var(--text);
}
.stButton button:hover, .stDownloadButton button:hover {
    border-color: var(--orange); color: var(--orange);
}
.stButton button[kind="primary"],
.stButton button[data-testid="stBaseButton-primary"] {
    background: var(--orange); border-color: var(--orange);
    color: #0B0B0C; font-weight: 600;
}
.stButton button[kind="primary"]:hover,
.stButton button[data-testid="stBaseButton-primary"]:hover {
    background: var(--orange-hover); border-color: var(--orange-hover); color: #0B0B0C;
}
section[data-testid="stSidebar"] .stButton button { width: 100%; }

/* Inputs */
div[data-baseweb="input"], div[data-baseweb="select"] > div, .stTextArea textarea {
    background: var(--surface) !important; border-color: var(--border) !important;
}
div[data-baseweb="input"]:focus-within { border-color: var(--orange) !important; }
div[data-testid="stFileUploader"] section {
    background: var(--surface); border: 1px dashed #3A3A40; border-radius: 12px;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] { gap: 1.6rem; border-bottom: 1px solid var(--border); }
.stTabs [data-baseweb="tab"] { color: var(--muted); padding: .6rem 0; background: transparent; }
.stTabs [aria-selected="true"] { color: var(--orange) !important; }
.stTabs [data-baseweb="tab-highlight"] { background: var(--orange) !important; }
</style>
""",
    unsafe_allow_html=True,
)


# ── History storage ───────────────────────────────────────────────────────────
def load_history() -> list:
    try:
        with open(HISTORY_FILE, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


def save_history() -> None:
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(st.session_state.history, f, ensure_ascii=False, indent=2)


def find_entry(entry_id):
    return next((e for e in st.session_state.history if e["id"] == entry_id), None)


# ── Media helpers ─────────────────────────────────────────────────────────────
def youtube_id(url: str):
    url = url.strip()
    if "://" not in url:
        url = "https://" + url
    try:
        parsed = urllib.parse.urlparse(url)
    except ValueError:
        return None
    host = (parsed.hostname or "").removeprefix("www.").removeprefix("m.")
    parts = [p for p in parsed.path.split("/") if p]
    video_id = None
    if host == "youtu.be" and parts:
        video_id = parts[0]
    elif host in ("youtube.com", "music.youtube.com"):
        if parsed.path == "/watch":
            video_id = urllib.parse.parse_qs(parsed.query).get("v", [None])[0]
        elif len(parts) > 1 and parts[0] in ("shorts", "embed", "live"):
            video_id = parts[1]
    if video_id and len(video_id) == 11 and video_id.replace("-", "").replace("_", "").isalnum():
        return video_id
    return None


@st.cache_data(show_spinner=False, ttl=3600)
def youtube_info(video_id: str) -> dict:
    """Title and channel from YouTube's public oEmbed endpoint (no API key)."""
    query = urllib.parse.urlencode(
        {"url": f"https://www.youtube.com/watch?v={video_id}", "format": "json"}
    )
    try:
        with urllib.request.urlopen(f"https://www.youtube.com/oembed?{query}", timeout=5) as r:
            return json.load(r)
    except (OSError, ValueError):
        return {}


def youtube_thumbnail(video_id: str) -> str:
    return f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"


def save_upload(uploaded_file):
    """Save under a content hash so two files with the same name don't collide."""
    data = uploaded_file.getvalue()
    digest = hashlib.sha1(data).hexdigest()[:12]
    folder = os.path.join(UPLOAD_DIR, digest)
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, os.path.basename(uploaded_file.name))
    if not os.path.exists(path):
        with open(path, "wb") as f:
            f.write(data)
    return path, digest


def make_cover(path: str, digest: str):
    """Grab a video frame, or the embedded album art of an audio file."""
    cover = os.path.join(COVER_DIR, f"{digest}.jpg")
    if os.path.exists(cover):
        return cover
    if not shutil.which("ffmpeg"):
        return None
    for seek in ("1", "0"):  # second try covers very short clips and album art
        try:
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-ss", seek, "-i", path,
                 "-an", "-frames:v", "1", "-vf", "scale=640:-2", cover],
                capture_output=True,
                timeout=30,
            )
        except (OSError, subprocess.TimeoutExpired):
            return None
        if os.path.exists(cover) and os.path.getsize(cover) > 0:
            return cover
    return None


def cover_html(source, small: bool = False) -> str:
    size = " cover-small" if small else ""
    if source and source.startswith("http"):
        return f'<img class="cover{size}" src="{html.escape(source)}">'
    if source and os.path.exists(source):
        with open(source, "rb") as f:
            encoded = base64.b64encode(f.read()).decode()
        return f'<img class="cover{size}" src="data:image/jpeg;base64,{encoded}">'
    return f'<div class="cover cover-empty{size}">♪</div>'


def media_card(cover, title: str, meta: str, pill: str) -> None:
    left, right = st.columns([2, 3], gap="large")
    with left:
        st.markdown(cover_html(cover), unsafe_allow_html=True)
    with right:
        st.markdown(
            f'<span class="pill">{html.escape(pill)}</span>'
            f'<div class="media-title">{html.escape(title)}</div>'
            f'<div class="media-meta">{html.escape(meta)}</div>',
            unsafe_allow_html=True,
        )


def label(text: str) -> None:
    st.markdown(f'<div class="label">{text}</div>', unsafe_allow_html=True)


# ── State ─────────────────────────────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = load_history()
st.session_state.setdefault("chains", {})   # rag_chain objects (memory only)
st.session_state.setdefault("chats", {})    # one chat per video
st.session_state.setdefault("active_id", None)
st.session_state.setdefault("form_key", 0)  # bump to clear the inputs


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        '<div class="brand"><div class="brand-mark">▶</div>'
        '<div class="brand-name">Video Assistant</div></div>',
        unsafe_allow_html=True,
    )

    if st.button("＋ New analysis", type="primary", key="new"):
        st.session_state.active_id = None
        st.session_state.form_key += 1
        st.rerun()

    count = len(st.session_state.history)
    st.markdown(
        f'<div class="stat"><div class="stat-number">{count}</div>'
        f'<div class="stat-text">{"video" if count == 1 else "videos"} analyzed</div></div>',
        unsafe_allow_html=True,
    )

    label("History")
    if not count:
        st.caption("Your analyzed videos will appear here.")

    for entry in st.session_state.history:
        thumb, name = st.columns([1, 2.4], vertical_alignment="center")
        with thumb:
            st.markdown(cover_html(entry["cover"], small=True), unsafe_allow_html=True)
        with name:
            title = entry["result"]["title"]
            short = title if len(title) <= 42 else title[:40].rstrip() + "…"
            is_active = entry["id"] == st.session_state.active_id
            if st.button(
                short,
                key=f"open_{entry['id']}",
                help=title,
                type="primary" if is_active else "secondary",
            ):
                st.session_state.active_id = entry["id"]
                st.rerun()

    if count:
        st.divider()
        if st.button("Clear history", key="clear"):
            st.session_state.history = []
            st.session_state.chains = {}
            st.session_state.chats = {}
            st.session_state.active_id = None
            save_history()
            st.rerun()


# ── New analysis screen ───────────────────────────────────────────────────────
def input_screen() -> None:
    st.markdown(
        '<div class="hero"><h1>Understand any video <em>faster.</em></h1>'
        "<p>Paste a YouTube link or upload a file to get a summary, transcript "
        "and answers to your questions.</p></div>",
        unsafe_allow_html=True,
    )
    key = st.session_state.form_key

    mode = st.radio(
        "Source", ["YouTube URL", "Upload file"],
        horizontal=True, label_visibility="collapsed", key=f"mode_{key}",
    )
    col_input, col_lang = st.columns([4, 1])
    with col_lang:
        language = st.selectbox(
            "Language", ["english", "hinglish"], format_func=str.title,
            label_visibility="collapsed", key=f"lang_{key}",
        )

    url, uploaded = "", None
    with col_input:
        if mode == "YouTube URL":
            url = st.text_input(
                "YouTube URL", placeholder="https://www.youtube.com/watch?v=...",
                label_visibility="collapsed", key=f"url_{key}",
            ).strip()
        else:
            uploaded = st.file_uploader(
                "Upload video or audio", type=VIDEO_TYPES + AUDIO_TYPES,
                label_visibility="collapsed", key=f"file_{key}",
            )

    # Live preview, shown before analysis starts
    source, source_label, cover, source_key = None, "", None, None
    if url:
        video_id = youtube_id(url)
        if not video_id:
            st.warning("That doesn't look like a YouTube video link.")
        else:
            info = youtube_info(video_id)
            source, source_label, source_key = url, url, video_id
            cover = youtube_thumbnail(video_id)
            media_card(cover, info.get("title", "YouTube video"),
                       info.get("author_name", url), "YouTube")
    elif uploaded is not None:
        source, source_key = save_upload(uploaded)
        source_label = uploaded.name
        cover = make_cover(source, source_key)
        extension = uploaded.name.rsplit(".", 1)[-1].lower()
        media_card(cover, uploaded.name, f"{uploaded.size / 1_048_576:.1f} MB" if uploaded.size >= 1_048_576 else f"{uploaded.size / 1024:.0f} KB",
                   "Audio" if extension in AUDIO_TYPES else "Video")
        if extension in AUDIO_TYPES:
            st.audio(source)
        elif extension in BROWSER_VIDEO:
            with st.expander("Play preview"):
                st.video(source)
        else:
            st.caption(f"Browsers can't play .{extension} files, but analysis still works.")

    if not st.button("Analyze", type="primary", disabled=source is None, key="analyze"):
        return

    with st.status("Processing media...", expanded=True) as status:
        try:
            result = run_pipeline(source, language=language, on_status=status.write)
        except Exception as exc:
            status.update(label="Processing failed", state="error", expanded=True)
            st.error(str(exc))
            return
        status.update(label="Analysis complete", state="complete", expanded=False)

    entry_id = f"{source_key}-{language}"
    st.session_state.chains[entry_id] = result.pop("rag_chain")
    st.session_state.chats[entry_id] = []
    entry = {
        "id": entry_id,
        "source": source_label,
        "language": language.title(),
        "cover": cover,
        "date": datetime.now().strftime("%d %b %Y, %H:%M"),
        "result": result,
    }
    others = [e for e in st.session_state.history if e["id"] != entry_id]
    st.session_state.history = [entry] + others
    st.session_state.active_id = entry_id
    save_history()
    st.rerun()


# ── Results screen ────────────────────────────────────────────────────────────
def results_screen(entry: dict) -> None:
    res = entry["result"]
    media_card(entry["cover"], res["title"],
               f"{entry['source']}  ·  {entry['date']}", entry["language"])
    st.write("")

    tab_overview, tab_transcript = st.tabs(["Overview", "Transcript"])

    with tab_overview:
        with st.container(border=True):
            label("Summary")
            st.markdown(res["summary"])
        col_a, col_b = st.columns(2)
        with col_a, st.container(border=True):
            label("Action items")
            st.markdown(res["action_items"])
        with col_b, st.container(border=True):
            label("Key decisions")
            st.markdown(res["key_decisions"])
        with st.container(border=True):
            label("Open questions")
            st.markdown(res["open_questions"])

        with st.container(border=True):
            label("Ask your questions regarding videos or anything else")
            chat = st.session_state.chats.setdefault(entry["id"], [])
            for msg in chat:
                with st.chat_message(msg["role"], avatar=AVATARS[msg["role"]]):
                    st.markdown(msg["content"])

            with st.form(key=f"ask_form_{entry['id']}", clear_on_submit=True):
                col_q, col_btn = st.columns([5, 1], vertical_alignment="bottom")
                with col_q:
                    question = st.text_input(
                        "Follow-up question",
                        placeholder="Ask a follow-up question about this video...",
                        label_visibility="collapsed",
                    )
                with col_btn:
                    submitted = st.form_submit_button("Ask", type="primary")

            if submitted and question.strip():
                q_text = question.strip()
                with st.chat_message("user", avatar=AVATARS["user"]):
                    st.markdown(q_text)
                with st.chat_message("assistant", avatar=AVATARS["assistant"]):
                    try:
                        chain = st.session_state.chains.get(entry["id"])
                        if chain is None:
                            with st.spinner("Indexing transcript..."):
                                chain = build_rag_chain(res["transcript"])
                                st.session_state.chains[entry["id"]] = chain
                        with st.spinner("Thinking..."):
                            answer = ask_question(chain, q_text)
                    except Exception as exc:
                        st.error(str(exc))
                        return
                    st.markdown(answer)
                chat.append({"role": "user", "content": q_text})
                chat.append({"role": "assistant", "content": answer})

    with tab_transcript:
        st.download_button("Download .txt", res["transcript"],
                           file_name="transcript.txt", mime="text/plain")
        st.text_area("Transcript", res["transcript"], height=420,
                     label_visibility="collapsed", key=f"transcript_{entry['id']}")


active = find_entry(st.session_state.active_id)
if active:
    results_screen(active)
else:
    input_screen()