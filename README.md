# ai-ops-lab

A small Python experiment: can a local model help with repetitive IT operations without losing the original evidence?

The idea came from report-processing and troubleshooting workflows. Instead of starting with a chatbot framework, this version starts with ordinary text files, a simple parser, a retrieval index, and an optional local model. Everything in the demo is synthetic.

## Run it

Requires Python 3.10+; no Python packages or API key for the baseline.

```bash
python demo_data.py
python -m aiops reports examples/reports
python -m aiops ask examples/knowledge "Why is my workstation showing a 169.254 address?"
python -m aiops triage examples/knowledge "All users report networking issues"
python -m unittest -v test_aiops
python benchmark.py
```

Each command returns structured JSON. Use `--output results.json` to save output.

## What's being tested

| Experiment | Approach |
| --- | --- |
| Batch report review | Extract lines with warnings, errors and resolutions across multiple reports. Optionally ask a model to summarize each one. |
| Runbook search | Overlapping line-based chunks, BM25 ranking, filenames and line ranges. Optional generated answer with source IDs. |
| IT ticket triage | Rules for category and estimated urgency, then runbook lookup. Human review is always required. |

The retrieval path is deliberately simple:

```mermaid
flowchart LR
    A[Question] --> B[BM25 index]
    C[Text runbooks] --> B
    B --> D[Ranked passages]
    D --> E[Extractive answer]
    D --> F[Optional LLM]
    F --> G[Source ID validation]
```

## One example

A query about DHCP and a 169.254 address returns the synthetic network runbook first. The response includes the source filename, line range and a ranking score, rather than only a generated answer.

```json
{
  "mode": "retrieval",
  "sources": [
    {"id": "S1", "file": "network.md", "lines": [1, 7]}
  ],
  "citation_check": "extractive"
}
```

(Abbreviated output.)

## Baseline results

On Dec 29, 2026, the 16 unit tests passed under Python 3.12. A small hand-labelled search benchmark over five synthetic runbooks produced:

| Measurement | Result |
| --- | --- |
| Correct first result (8 in-domain queries) | 8/8 |
| Expected document in first 3 results | 8/8 |
| No results for unrelated questions | 2/2 |

These are sanity checks on deliberately small examples, **not production accuracy claims**. The benchmark includes obvious keyword overlaps and does not measure semantic recall, latency or generated-answer quality.

## Try a model

Start an OpenAI-compatible local model endpoint (e.g. Ollama) with a model installed. The default endpoint and model are configurable.

```bash
export AIOPS_BASE_URL=http://127.0.0.1:11434/v1
export AIOPS_MODEL=qwen2.5:3b
python -m aiops ask examples/knowledge "How should I handle a password reset?" --llm
```

PowerShell:

```powershell
$env:AIOPS_BASE_URL = "http://127.0.0.1:11434/v1"
$env:AIOPS_MODEL = "qwen2.5:3b"
python -m aiops triage examples/knowledge "Workstation has a 169.254 address" --llm
```

Set `AIOPS_API_KEY` only if the configured service needs one. The optional model path sends retrieved text to that service, so use synthetic or authorized data only. The current automated tests mock model responses; live inference and answer-quality evaluation are next steps.

## What I would test next

- Paraphrased questions that don't share keywords with the right runbook.
- BM25 versus a local embedding index using the same labelled questions.
- Whether each generated claim is actually supported by its cited passage.
- Latency and memory use on a local GPU.

Retrieval and report analysis use separate, task-specific prompts. The former expects exact source IDs or explicit abstention; the latter uses report line references. The retrieval citation check validates ID membership, not whether a claim is entailed by the cited text. The triage rules aren't a replacement for a real organization's escalation policy.

## Files

`aiops.py` — CLI, retrieval index, model client and workflows  
`demo_data.py` — reproducible synthetic input files  
`test_aiops.py` — regression tests  
`benchmark.py` — small labelled retrieval evaluation

Experimental prototype, prepared with AI-assisted development. No employer records or systems are included.
