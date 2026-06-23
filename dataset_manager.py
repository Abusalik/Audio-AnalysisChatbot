"""Dataset manager for storing and retrieving audio analysis documents."""

import json
import os
import uuid
from datetime import datetime, timezone
from typing import Any


class DatasetManager:
    """Persists audio transcripts and analysis metadata as JSON documents."""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)
        self.index_path = os.path.join(self.data_dir, "index.json")
        self._index = self._load_index()

    def _load_index(self) -> list[dict[str, Any]]:
        if os.path.exists(self.index_path):
            with open(self.index_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def _save_index(self) -> None:
        with open(self.index_path, "w", encoding="utf-8") as f:
            json.dump(self._index, f, indent=2, ensure_ascii=False)

    def save_document(
        self,
        filename: str,
        transcript: str,
        analysis: dict[str, Any],
    ) -> str:
        doc_id = str(uuid.uuid4())
        created_at = datetime.now(timezone.utc).isoformat()

        document = {
            "id": doc_id,
            "filename": filename,
            "transcript": transcript,
            "analysis": analysis,
            "created_at": created_at,
        }

        doc_path = os.path.join(self.data_dir, f"{doc_id}.json")
        with open(doc_path, "w", encoding="utf-8") as f:
            json.dump(document, f, indent=2, ensure_ascii=False)

        self._index.append(
            {
                "id": doc_id,
                "filename": filename,
                "created_at": created_at,
                "word_count": len(transcript.split()),
                "summary": analysis.get("summary", "")[:120],
            }
        )
        self._save_index()
        return doc_id

    def get_document(self, doc_id: str) -> dict[str, Any] | None:
        doc_path = os.path.join(self.data_dir, f"{doc_id}.json")
        if not os.path.exists(doc_path):
            return None
        with open(doc_path, "r", encoding="utf-8") as f:
            return json.load(f)

    def list_documents(self) -> list[dict[str, Any]]:
        return sorted(self._index, key=lambda d: d["created_at"], reverse=True)

    def delete_document(self, doc_id: str) -> bool:
        doc_path = os.path.join(self.data_dir, f"{doc_id}.json")
        if not os.path.exists(doc_path):
            return False
        os.remove(doc_path)
        self._index = [d for d in self._index if d["id"] != doc_id]
        self._save_index()
        return True

    def search_documents(self, query: str) -> list[dict[str, Any]]:
        query_lower = query.lower()
        results = []
        for entry in self._index:
            doc = self.get_document(entry["id"])
            if not doc:
                continue
            haystack = " ".join(
                [
                    doc.get("filename", ""),
                    doc.get("transcript", ""),
                    doc.get("analysis", {}).get("summary", ""),
                    " ".join(doc.get("analysis", {}).get("keywords", [])),
                ]
            ).lower()
            if query_lower in haystack:
                results.append(entry)
        return results
