"""Audio processing module with speech recognition."""

import os
import tempfile

import speech_recognition as sr
from pydub import AudioSegment


SUPPORTED_EXTENSIONS = {".wav", ".mp3", ".ogg", ".flac", ".m4a", ".webm"}


class AudioProcessor:
    """Transcribes audio files to text using Google Speech Recognition."""

    def __init__(self):
        self.recognizer = sr.Recognizer()

    def is_supported(self, filename: str) -> bool:
        ext = os.path.splitext(filename)[1].lower()
        return ext in SUPPORTED_EXTENSIONS

    def _to_wav(self, audio_path: str) -> str:
        ext = os.path.splitext(audio_path)[1].lower()
        if ext == ".wav":
            return audio_path

        audio = AudioSegment.from_file(audio_path)
        audio = audio.set_channels(1).set_frame_rate(16000)
        temp_wav = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        temp_wav.close()
        audio.export(temp_wav.name, format="wav")
        return temp_wav.name

    def transcribe(self, audio_path: str) -> dict:
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")

        converted_path = None
        try:
            converted_path = self._to_wav(audio_path)
            with sr.AudioFile(converted_path) as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio_data = self.recognizer.record(source)

            try:
                transcript = self.recognizer.recognize_google(audio_data)
            except sr.UnknownValueError:
                transcript = ""
            except sr.RequestError as exc:
                raise RuntimeError(
                    "Speech recognition service unavailable. Check your internet connection."
                ) from exc

            duration_seconds = self._get_duration_seconds(converted_path)
            return {
                "transcript": transcript.strip(),
                "duration_seconds": duration_seconds,
                "word_count": len(transcript.split()) if transcript else 0,
            }
        finally:
            if converted_path and converted_path != audio_path:
                if os.path.exists(converted_path):
                    os.remove(converted_path)

    def _get_duration_seconds(self, wav_path: str) -> float:
        with sr.AudioFile(wav_path) as source:
            return round(source.DURATION, 2)
