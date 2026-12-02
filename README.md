# filing_analyst_agent

Mimics the work of financial analysts: an AI agent that answers questions about company 10-K filings and cites the exact parts of the filing it used.

Built with Python, the Anthropic API, and ChromaDB. No LangChain — the retrieval pipeline and (later) the agent loop are written by hand so every step is visible.

## Example

```
$ python ask.py
Apple's total net sales were $478,834 million in 2026 [[apple_10k_205]].
For comparison, total net sales were $416,161 million in 2025 and
$391,035 million in 2024 [[apple_10k_205]].
```

Each `[[apple_10k_...]]` tag points to the chunk of the filing the fact came from, so every answer can be checked against the source.

## How it works

1. **Extract** — parse the 10-K HTML with BeautifulSoup, strip hidden XBRL blocks, and save clean text.
2. **Chunk** — split the text into overlapping 1,000-character chunks (800-character step), each with an ID like `apple_10k_205`.
3. **Embed** — store the chunks in a persistent ChromaDB collection, which embeds them with its built-in model.
4. **Retrieve** — embed the question and pull the 5 closest chunks.
5. **Answer** — send the labeled chunks and the question to Claude, with instructions to use only the given context, cite chunk IDs, and reply "not found" when the answer isn't there.

## Project structure

```
filing_analyst_agent/
├── ask.py              # question → retrieve chunks → Claude → cited answer
├── ingest/             # run once to build the data
│   ├── extract_text.py #   10-K HTML → clean text
│   ├── chunk_text.py   #   text → overlapping chunks (JSON)
│   └── embed_chunks.py #   chunks → ChromaDB
├── experiments/        # one-off tests
│   ├── hello_llm.py    #   first Anthropic API call
│   └── search_test.py  #   checks retrieval quality by hand
├── eval/               # evaluation (in progress)
├── data/               # filings, chunks, and the ChromaDB store (git-ignored)
└── requirements.txt
```

## Setup

```bash
git clone https://github.com/chrisjd409-new/filing_analyst_agent.git
cd filing_analyst_agent

python -m venv filing_analyst_env
source filing_analyst_env/bin/activate
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root with your Anthropic API key:

```
anthropic_api_key=sk-ant-...
```

Download Apple's 10-K as HTML from [SEC EDGAR](https://www.sec.gov/edgar/search/) and save it as `data/apple_first_10k.html`.

## Usage

Run every command from the project root (relative paths depend on it).

Build the data once:

```bash
python ingest/extract_text.py
python ingest/chunk_text.py
python ingest/embed_chunks.py
```

Ask a question (edit `question` in `ask.py`):

```bash
python ask.py
```

## Roadmap

- [x] **Stage 1** — Call an LLM from Python
- [x] **Stage 2** — Plain RAG on one 10-K with cited answers
- [ ] **Stage 3** — Evaluation: 20 questions with known answers, measure accuracy
- [ ] **Stage 4** — Agentic version: `search_filings` and `calculate` tools with a hand-written agent loop
- [ ] **Stage 5** — Streamlit app, write-up, and demo video

## Known limitations

- Vector search always returns 5 chunks, even when none are relevant. The prompt's "not found" rule is the current safeguard.
- Chunks are cut by character count, so they can start or end mid-word.
- Financial tables are flattened to one value per line during extraction.

These are the cases Stage 3 is designed to measure.