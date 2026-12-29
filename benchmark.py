"""A small hand-labelled retrieval experiment on synthetic runbooks."""
from pathlib import Path
import tempfile
from aiops import Index, load_chunks
from demo_data import create

CASES = [
    ("Windows workstation has a 169.254 address; DHCP failed", "network.md"),
    ("How do I handle a locked account and MFA?", "identity.md"),
    ("Windows updates and slow workstation", "endpoint.md"),
    ("CSV import duplicate identifiers and required fields", "application.md"),
    ("User opened a phishing email and suspects malware", "security.md"),
    ("VPN connection unavailable and incorrect DNS settings", "network.md"),
    ("Password reset verification", "identity.md"),
    ("Excel import validation", "application.md"),
    ("Astrophysics telescope calibration", None),
    ("Explain sourdough fermentation", None),
]

def run():
    with tempfile.TemporaryDirectory() as d:
        create(d)
        index = Index(load_chunks(Path(d)/"examples/knowledge"))
        top1 = recall3 = absent = 0
        for query, expected in CASES:
            hits = index.search(query, k=3)
            names = [chunk.file for chunk, score in hits]
            if expected is not None:
                top1 += bool(names and names[0] == expected)
                recall3 += expected in names
            else:
                absent += not names
            print(f"{'PASS' if (names and names[0] == expected) or (not names and expected is None) else 'MISS'} | {query} | {names}")
        n = sum(expected is not None for _, expected in CASES)
        print(f"Top-1: {top1}/{n}; recall@3: {recall3}/{n}; no-match abstention: {absent}/{len(CASES)-n}")
        return {"top1":top1, "recall3":recall3, "positive_cases":n, "abstained":absent, "negative_cases":len(CASES)-n}

if __name__ == "__main__":
    run()
