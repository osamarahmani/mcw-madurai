"""Find answers in the local collection of official college sources."""

import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import urlsplit


CORPUS_PATH = Path(__file__).with_name("data") / "college-corpus.jsonl"
STOP = set("""
    a about all an and are as at be before by can could did do does for from get give had has have how
    i if in information is it its list me more my of on or please say see tell that the their there this
    to was were what when where which who will with would you your college mcw mangayarkarasi madurai
    paravai arts science women campus institution page programme program study undergraduate postgraduate
    offered offer course courses published contain include details use have conducts conducted organize
    event hold held happen happened take took place celebrate celebrated
""".split())


def terms(text):
    words = re.findall(r"\b[^\W_]+\b", text.casefold())
    keywords = set()
    for word in words:
        if len(word) < 2 or word in STOP:
            continue
        if len(word) > 5 and word.endswith("ies"):
            word = word[:-3] + "y"
        elif len(word) > 4 and word.endswith("s") and not word.endswith(("ss", "us", "ics")):
            word = word[:-1]
        keywords.add(word)
    return keywords


class GroundedCorpus:
    def __init__(self, path=CORPUS_PATH, selector=None):
        self.selector = selector
        self.passages = []
        self.index = defaultdict(set)
        self.title_terms = []
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                row = json.loads(line)
                if urlsplit(row["url"]).hostname != "mcw-madurai.ac.in":
                    continue
                for section in row["sections"]:
                    self.add_passage(row, section)

    def add_passage(self, row, section):
        title = row["title"] or "College website"
        title = title.replace("-", " ") if title.islower() else title
        heading = section["heading"]
        url = row["url"]
        if section.get("page"):
            url += f"#page={section['page']}"
        text = section["text"]
        if len(text.split()) < 6:
            return
        index = len(self.passages)
        self.passages.append({"title": title, "heading": heading, "text": text, "url": url, "kind": row["kind"]})
        heading_terms = terms(f"{title} {heading}")
        self.title_terms.append(heading_terms)
        for keyword in heading_terms | terms(text):
            self.index[keyword].add(index)

    def search(self, question):
        query = terms(question)
        if not query or any(keyword not in self.index for keyword in query):
            return []
        matching = Counter()
        for keyword in query:
            count = len(self.index[keyword])
            weight = math.log1p(len(self.passages) / count)
            for index in self.index[keyword]:
                if query & self.title_terms[index]:
                    matching[index] += weight * (2 if keyword in self.title_terms[index] else 1)
        coverage = set.intersection(*(self.index[keyword] for keyword in query))
        candidates, urls = [], set()
        for index, _ in matching.most_common():
            passage = self.passages[index]
            if index not in coverage or passage["url"] in urls:
                continue
            if len(query) == 1 and passage["kind"] == "pdf":
                continue
            urls.add(passage["url"])
            candidates.append(passage)
            if len(candidates) == 3:
                break
        return candidates

    def answer(self, question):
        candidates = self.search(question)
        if not candidates:
            return None

        query = terms(question)
        direct_matches = []
        for passage in candidates:
            title = terms(passage["title"])
            if query <= title | terms(passage["heading"]):
                direct_matches.append((len(query & title), passage))
        if direct_matches:
            best_title_match = max(score for score, _ in direct_matches)
            candidates = [passage for score, passage in direct_matches if score == best_title_match]
        if self.selector:
            selected = self.selector.select(question, candidates)
            if selected is None and direct_matches:
                selected = candidates[0]
        else:
            selected = candidates[0]
        if not selected:
            return None
        lines = selected["text"].splitlines()
        if len(lines) > 1:
            text = "- " + "\n- ".join(lines)
        else:
            text = lines[0]
        return {
            "answer": selected["heading"] + "\n\n" + text,
            "sources": [{"title": selected["title"], "url": selected["url"]}],
        }


def load_corpus():
    if not CORPUS_PATH.is_file():
        return None
    selector = None
    if (Path(__file__).with_name("model") / "mcw-selector.safetensors").is_file():
        try:
            from training.selector import CollegeSelector
        except ImportError:
            print("College sources loaded. Use the project training environment to enable the fine-tuned model.", flush=True)
        else:
            selector = CollegeSelector()
            selector.load()
            print("College sources and fine-tuned model loaded.", flush=True)
    return GroundedCorpus(selector=selector)
