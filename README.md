# filing_analyst_agent

An AI agent that answers questions about Apple's 10-K filing and cites the exact parts of the filing it used.

Built with Python, the Anthropic API, ChromaDB, and Streamlit. No LangChain: the retrieval pipeline and the agent loop are written by hand so every step is visible.

## Example

```
$ python ask.py
Apple's total net sales were $478,834 million for 2026, $416,161 million for 2025,
and $391,035 million for 2024 [[apple_10k_205]] [[apple_10k_186]].
```

Each `[[apple_10k_...]]` tag is the ID of the chunk the fact came from, so answers can be checked against the source.

## How it works

1. **Extract**: parse the 10-K HTML with BeautifulSoup and save clean text.
2. **Chunk**: split the text into overlapping 1,000-character chunks, each with an ID.
3. **Embed**: store the chunks in ChromaDB, which embeds them with its built-in model.
4. **Answer**: use one of two versions:
   - **Plain RAG** (`ask.py`): retrieves the 5 closest chunks once, then answers.
   - **Agent** (`agent.py`): Claude chooses between two tools, `search_filings` and `calculate`, and can search again or do math before answering. The loop stops after 8 steps.

Both versions are told to use only the filing and to reply "not found" when it doesn't contain the answer.

## Results

| Version | Score |
|---|---|
| Plain RAG | 8/10 |
| Agent | 10/10 |

Plain RAG missed R&D expense and total assets because its single search didn't return the chunks with those numbers. The agent, which can search more than once, answered both correctly.

This is one run on 10 questions, so it shows where the agent helps rather than giving a precise accuracy figure.

## Project structure

```
filing_analyst_agent/
├── ask.py              # plain RAG
├── agent.py            # agent loop with search and calculate tools
├── app.py              # Streamlit page
├── ingest/             # run once to build the data
│   ├── extract_text.py
│   ├── chunk_text.py
│   └── embed_chunks.py
├── eval/
│   ├── questions.py    # 10 questions with known answers
│   └── run_eval.py     # runs them and prints a score
├── experiments/        # one-off tests
├── data/               # filing, chunks, and database (git-ignored)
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

Create a `.env` file in the project root:

```
anthropic_api_key=your-key-here
```

Download Apple's fiscal 2026 10-K as HTML from [SEC EDGAR](https://www.sec.gov/edgar/search/) and save it as `data/apple_first_10k.html`.

## Usage

Run everything from the project root.

Build the data once:

```bash
python ingest/extract_text.py
python ingest/chunk_text.py
python ingest/embed_chunks.py
```

Open the app:

```bash
python -m streamlit run app.py
```

Run the eval:

```bash
python -m eval.run_eval rag
python -m eval.run_eval agent
```

## Known limitations

- Only one filing is loaded: Apple's 10-K for fiscal 2026.
- Vector search always returns 5 chunks, even when none are relevant.
- Chunks are cut by character count, so they can start or end mid-word.
- The eval is small and only checks for matching text, so it can miss a correct number inside a wrong sentence.