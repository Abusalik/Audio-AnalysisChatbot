"""NLP engine for text analysis and chatbot responses."""

import re
from collections import Counter
from typing import Any

import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize


def _ensure_nltk_data() -> None:
    resources = [
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("corpora/stopwords", "stopwords"),
    ]
    for path, package in resources:
        try:
            nltk.data.find(path)
        except LookupError:
            nltk.download(package, quiet=True)


class NLPEngine:
    """Analyzes transcripts and answers questions about audio content."""

    def __init__(self):
        _ensure_nltk_data()
        self.stop_words = set(stopwords.words("english"))

    def analyze(self, text: str) -> dict[str, Any]:
        if not text.strip():
            return {
                "summary": "No speech detected in the audio.",
                "keywords": [],
                "sentiment": "neutral",
                "sentence_count": 0,
                "word_count": 0,
                "topics": [],
            }

        sentences = sent_tokenize(text)
        words = [
            w.lower()
            for w in word_tokenize(text)
            if w.isalpha() and w.lower() not in self.stop_words
        ]
        keywords = [word for word, _ in Counter(words).most_common(10)]
        summary = self._summarize(sentences)
        sentiment = self._estimate_sentiment(text)
        topics = self._extract_topics(keywords)

        return {
            "summary": summary,
            "keywords": keywords,
            "sentiment": sentiment,
            "sentence_count": len(sentences),
            "word_count": len(text.split()),
            "topics": topics,
        }

    def _summarize(self, sentences: list[str], max_sentences: int = 3) -> str:
        if not sentences:
            return ""
        if len(sentences) <= max_sentences:
            return " ".join(sentences)
        scored = []
        word_freq = Counter(
            w.lower()
            for s in sentences
            for w in word_tokenize(s)
            if w.isalpha() and w.lower() not in self.stop_words
        )
        for idx, sentence in enumerate(sentences):
            score = sum(word_freq.get(w.lower(), 0) for w in word_tokenize(sentence) if w.isalpha())
            scored.append((score, idx, sentence))
        top = sorted(scored, reverse=True)[:max_sentences]
        top.sort(key=lambda item: item[1])
        return " ".join(s for _, _, s in top)

    def _estimate_sentiment(self, text: str) -> str:
        positive = {
            "good", "great", "excellent", "happy", "love", "wonderful",
            "amazing", "positive", "success", "best", "thank", "thanks",
        }
        negative = {
            "bad", "terrible", "awful", "sad", "hate", "worst", "problem",
            "fail", "failed", "negative", "wrong", "error", "issue",
        }
        tokens = {w.lower() for w in word_tokenize(text) if w.isalpha()}
        pos = len(tokens & positive)
        neg = len(tokens & negative)
        if pos > neg:
            return "positive"
        if neg > pos:
            return "negative"
        return "neutral"

    def _extract_topics(self, keywords: list[str]) -> list[str]:
        return keywords[:5]

    def answer_question(self, question: str, context: dict[str, Any]) -> str:
        transcript = context.get("transcript", "")
        analysis = context.get("analysis", {})
        q = question.lower().strip()

        if not transcript:
            return "There is no transcript available for this audio file."

        if any(kw in q for kw in ("summary", "summarize", "overview", "about")):
            return analysis.get("summary") or self._summarize(sent_tokenize(transcript))

        if any(kw in q for kw in ("keyword", "keywords", "topics", "main points")):
            keywords = analysis.get("keywords", [])
            topics = analysis.get("topics", [])
            if keywords:
                return "Key topics: " + ", ".join(topics or keywords[:5]) + "."
            return "No significant keywords were extracted from this audio."

        if "sentiment" in q or "tone" in q or "mood" in q:
            sentiment = analysis.get("sentiment", "neutral")
            return f"The overall sentiment of the audio appears to be {sentiment}."

        if any(kw in q for kw in ("how long", "duration", "length")):
            duration = context.get("duration_seconds")
            if duration:
                minutes, seconds = divmod(int(duration), 60)
                return f"The audio is approximately {minutes}m {seconds}s long."
            word_count = analysis.get("word_count", 0)
            return f"The transcript contains about {word_count} words."

        if "word count" in q or "how many words" in q:
            return f"The transcript contains {analysis.get('word_count', len(transcript.split()))} words."

        if "transcript" in q or "full text" in q or "what was said" in q:
            preview = transcript[:800]
            suffix = "..." if len(transcript) > 800 else ""
            return f"Transcript excerpt: {preview}{suffix}"

        return self._contextual_answer(question, transcript, analysis)

    def _contextual_answer(
        self, question: str, transcript: str, analysis: dict[str, Any]
    ) -> str:
        sentences = sent_tokenize(transcript)
        question_words = {
            w.lower()
            for w in word_tokenize(question)
            if w.isalpha() and w.lower() not in self.stop_words
        }

        if not question_words:
            return (
                analysis.get("summary")
                or "I couldn't find a specific answer. Try asking about the summary, keywords, or sentiment."
            )

        scored_sentences = []
        for sentence in sentences:
            sentence_words = {w.lower() for w in word_tokenize(sentence) if w.isalpha()}
            overlap = len(question_words & sentence_words)
            if overlap > 0:
                scored_sentences.append((overlap, sentence))

        if scored_sentences:
            scored_sentences.sort(reverse=True)
            best = [s for _, s in scored_sentences[:2]]
            return "Based on the transcript: " + " ".join(best)

        keywords = analysis.get("keywords", [])
        if keywords:
            return (
                f"I couldn't find a direct match for your question. "
                f"The audio mainly discusses: {', '.join(keywords[:5])}."
            )
        return "I couldn't find relevant information in the transcript for that question."
