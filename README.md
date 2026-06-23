# Audio Analysis Chatbot

A Python + web UI application that transcribes audio files, runs NLP analysis on the resulting text, and lets you ask questions about the content through a chatbot interface.

## Features

- **Audio transcription** — Upload WAV, MP3, OGG, FLAC, M4A, or WEBM files and get automatic speech-to-text
- **NLP analysis** — Extracts summaries, keywords, sentiment, and topic tags from transcripts
- **Interactive chatbot** — Ask natural-language questions about any analyzed audio
- **Document library** — All analyses are saved locally and can be revisited anytime
- **Modern web UI** — Drag-and-drop upload, real-time chat, and analysis dashboard

## Project Structure

```
chatbot/
├── app.py                 # Main Flask application
├── audio_processor.py     # Speech recognition & audio conversion
├── nlp_engine.py          # Text analysis and Q&A engine
├── dataset_manager.py     # JSON-based document storage
├── setup.py               # Install dependencies & run tests
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html         # Web UI
├── .vscode/
│   └── launch.json        # VS Code debug configurations
├── data/                  # Stored analysis documents (auto-created)
└── uploads/               # Temporary upload folder (auto-created)
```

## Prerequisites

- Python 3.10+
- [FFmpeg](https://ffmpeg.org/download.html) — required by `pydub` for non-WAV audio formats

### Installing FFmpeg (Windows)

```powershell
winget install Gyan.FFmpeg
```

Or download from [ffmpeg.org](https://ffmpeg.org/download.html) and add to your PATH.

## Quick Start

### 1. Install dependencies

```powershell
python setup.py install
```

### 2. Run tests

```powershell
python setup.py
```

### 3. Start the server

```powershell
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

## VS Code

Open the project folder in VS Code. Two launch configurations are available under **Run and Debug**:

| Configuration | Description |
|---|---|
| **Audio Chatbot: Flask App** | Starts the web server with debugging |
| **Audio Chatbot: Setup & Test** | Runs the setup/test script |

Press `F5` and select a configuration to launch.

## Usage

1. **Upload** — Drag an audio file onto the upload zone or click to browse
2. **Review** — View the auto-generated summary, keywords, and sentiment
3. **Chat** — Ask questions like:
   - "Summarize this audio"
   - "What are the main keywords?"
   - "What is the sentiment?"
   - "What was said about [topic]?"

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Web UI |
| `GET` | `/api/documents` | List all analyzed documents |
| `GET` | `/api/documents/<id>` | Get a specific document |
| `DELETE` | `/api/documents/<id>` | Delete a document |
| `POST` | `/api/upload` | Upload and analyze an audio file |
| `POST` | `/api/chat` | Ask a question about a document |
| `GET` | `/api/search?q=...` | Search documents by keyword |

### Chat request example

```json
POST /api/chat
{
  "document_id": "uuid-here",
  "question": "What is the main topic?"
}
```

## How It Works

1. **Audio Processing** — Files are converted to WAV (via pydub/FFmpeg), then transcribed using Google Speech Recognition
2. **NLP Analysis** — NLTK tokenizes the text, extracts keywords, generates an extractive summary, and estimates sentiment
3. **Q&A Engine** — Matches your question against the transcript using keyword overlap and intent detection
4. **Storage** — Each analysis is saved as a JSON file in the `data/` directory

## Troubleshooting

| Issue | Solution |
|---|---|
| `No module named 'flask'` | Run `python setup.py install` |
| `ffmpeg not found` | Install FFmpeg and ensure it's on your PATH |
| Speech not detected | Use a clearer recording with minimal background noise |
| Recognition service error | Google Speech Recognition requires an internet connection |

## License

MIT
