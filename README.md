# MCW College Assistant

A small chat page for Mangayarkarasi College of Arts and Science for Women. It answers from the college’s official material and links to its sources. The app uses Python 3.10+ and plain HTML, CSS, and JavaScript.

## Run it

```sh
python3 app.py
```

Open [localhost:8000](http://localhost:8000). Try asking about admission documents, B.C.A. eligibility, or library hours. This works with the built-in answers and also uses keyword matching over the local source collection when present.

After collecting and training with the commands below, run `.training-env/bin/python app.py` to use the local fine-tuned model. The model selects passages from the collected sources and the app links each answer to the college website. Try asking about the National Service Scheme or the Anti-Ragging Committee.

## College data and model

Collection and training generate these files locally. Run the commands below after cloning the code.

- `data/college-corpus.jsonl` contains source URLs, titles, and extracted text grouped by section.
- `data/source-inventory.json` records the collection result for each URL attempted.
- `data/train.jsonl` and `data/validation.jsonl` contain source-selection examples and questions with insufficient evidence.
- `model/mcw-selector.safetensors` holds the trained adapter weights. It uses a pinned release of SmolLM2-135M-Instruct. [Base model](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct/tree/12fd25f77366fa6b3b4b768ec3050bf629380bac)
- `model/metrics.json` records validation results for the base and fine-tuned model.

The collection starts from the college’s public page and event sitemaps and follows official links to related pages and institutional PDFs. The collector uses extractable website and PDF text. Image text, signed-in portals, and student records fall outside this collection. The chatbot reads a local snapshot. See the linked college pages for current deadlines, fees, and availability.

## Refresh the collection and train

Use Python 3.10+ and Poppler’s `pdftotext`. The base model files are stored in `model/base`.

```sh
python3 -m venv .training-env
.training-env/bin/python -m pip install --index-url https://download.pytorch.org/whl/cpu 'torch==2.6.0+cpu'
.training-env/bin/python -m pip install 'transformers==4.57.6' 'Pillow>=10.4,<13' beautifulsoup4
.training-env/bin/hf download HuggingFaceTB/SmolLM2-135M-Instruct \
  --revision 12fd25f77366fa6b3b4b768ec3050bf629380bac --local-dir model/base \
  --include config.json generation_config.json tokenizer.json tokenizer_config.json special_tokens_map.json model.safetensors README.md
.training-env/bin/python training/collect.py
.training-env/bin/python training/train.py
```

Restart the chatbot after collection and training finish.

## Use a local LLM

With Ollama installed and running, download the model once and start the app in LLM mode. [Download Ollama](https://ollama.com/download)

```sh
ollama pull qwen2.5:1.5b
python3 app.py --llm
```

The model matches questions and follow-ups to sourced answers. The app displays the matching summaries and source links. If Ollama is unavailable, the app falls back to keyword matching. Both modes run locally and require no API key.

The campus photograph comes from the college website. [Mangayarkarasi College](https://mcw-madurai.ac.in/)
