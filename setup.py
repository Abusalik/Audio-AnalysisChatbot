"""Setup and test script for the Audio Analysis Chatbot."""

import subprocess
import sys


def run_command(cmd: list[str], description: str) -> bool:
    print(f"\n{'=' * 50}")
    print(f"  {description}")
    print(f"{'=' * 50}")
    result = subprocess.run(cmd, capture_output=False)
    return result.returncode == 0


def check_imports() -> bool:
    print("\n--- Checking imports ---")
    modules = ["flask", "speech_recognition", "pydub", "nltk"]
    failed = []
    for mod in modules:
        try:
            __import__(mod)
            print(f"  OK  {mod}")
        except ImportError:
            print(f"  FAIL  {mod}")
            failed.append(mod)
    return not failed


def test_nlp() -> bool:
    print("\n--- Testing NLP engine ---")
    from nlp_engine import NLPEngine

    engine = NLPEngine()
    sample = (
        "Welcome to the audio analysis chatbot. "
        "This tool transcribes speech and extracts keywords from your recordings. "
        "It provides summaries and answers questions about the content."
    )
    analysis = engine.analyze(sample)
    assert analysis["word_count"] > 0, "Word count should be positive"
    assert len(analysis["keywords"]) > 0, "Should extract keywords"
    print(f"  Summary: {analysis['summary'][:80]}...")
    print(f"  Keywords: {', '.join(analysis['keywords'][:5])}")
    print(f"  Sentiment: {analysis['sentiment']}")

    answer = engine.answer_question("What is this about?", {
        "transcript": sample,
        "analysis": analysis,
    })
    print(f"  Q&A test: {answer[:80]}...")
    return True


def test_dataset() -> bool:
    print("\n--- Testing dataset manager ---")
    import os
    import shutil

    test_dir = "data_test"
    if os.path.exists(test_dir):
        shutil.rmtree(test_dir)

    from dataset_manager import DatasetManager

    dm = DatasetManager(data_dir=test_dir)
    doc_id = dm.save_document(
        "test.wav",
        "Hello world this is a test transcript.",
        {"summary": "A test.", "keywords": ["hello", "test"], "sentiment": "neutral"},
    )
    doc = dm.get_document(doc_id)
    assert doc is not None
    assert doc["filename"] == "test.wav"
    assert len(dm.list_documents()) == 1

    shutil.rmtree(test_dir)
    print("  Dataset save/load/delete: OK")
    return True


def main() -> int:
    print("Audio Analysis Chatbot — Setup & Test")
    print("=" * 50)

    if len(sys.argv) > 1 and sys.argv[1] == "install":
        ok = run_command(
            [sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
            "Installing dependencies",
        )
        if not ok:
            print("\nInstall failed. Ensure pip is available.")
            return 1

    if not check_imports():
        print("\nMissing dependencies. Run:  python setup.py install")
        return 1

    try:
        test_nlp()
        test_dataset()
    except Exception as exc:
        print(f"\nTest failed: {exc}")
        return 1

    print("\n" + "=" * 50)
    print("  All checks passed!")
    print("  Start the app:  python app.py")
    print("  Then open:      http://127.0.0.1:5000")
    print("=" * 50)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
