from pathlib import Path

def make_samples():
    target = Path(__file__).parent / "m3" / "documents"
    target.mkdir(parents=True, exist_ok=True)
    (target / "brief.txt").write_text(
        "Assignment: Cloud Services Review\nWord limit: 1,500 words.\nSubmit by 20 December 2030.\n",
        encoding="utf-8")
    (target / "rubric.txt").write_text(
        "Understanding of topic: 25%\nComparison and analysis: 35%\nUse of evidence: 25%\nStructure and clarity: 15%\n",
        encoding="utf-8")

if __name__ == "__main__":
    make_samples()
