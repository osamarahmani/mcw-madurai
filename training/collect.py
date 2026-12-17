"""Collect public institutional pages from the official MCW website."""

import argparse
import hashlib
import json
import re
import subprocess
import threading
import time
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser

from bs4 import BeautifulSoup


ROOT = Path(__file__).resolve().parents[1]
SITE = "https://mcw-madurai.ac.in/"
HOST = urlsplit(SITE).hostname
AGENT = "MCWCollegeStudyBot/1.0"
FETCH_LIMIT = 12 * 1024 * 1024
REQUEST_INTERVAL = 0.28
ROBOTS = RobotFileParser()
RATE_LOCK = threading.Lock()
next_request = 0.0

SKIP_PATH = re.compile(r"(?:wp-admin|wp-json|wp-login|mcw_adm|xmlrpc|elementskit|wpr_|student[-_ ]?(?:list|profile|details)|(?:account|payment|enrollment)[-_ ]details|(?:^|/)(?:418-norman-street|brokerage|services|blog)/?)", re.I)
DOCUMENT_TOPICS = re.compile(r"admission|prospectus|calendar|syllabus|curriculum|annual.report|extension|scholarship|policy|aqar|self.study|aishe|nirf|accredit|library|handbook|development.plan|academic|certificate.course|[/_-]ssr[/_.-]", re.I)
PRIVATE_ROW = re.compile(r"(?:aadhaar\s*(?:no\.?|number)|\b(?:bank account|account no|account number|ifsc|register number|roll no|date of birth)\b)", re.I)


def canonical(url):
    parts = urlsplit(url)
    if parts.scheme not in ("http", "https") or parts.hostname != HOST or parts.username or parts.password:
        return None
    path = parts.path or "/"
    if SKIP_PATH.search(unquote(path)):
        return None
    return urlunsplit(("https", HOST, path, "", ""))


class OfficialRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not canonical(newurl) or not ROBOTS.can_fetch(AGENT, newurl):
            raise ValueError("redirect outside public college pages")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


OPENER = urllib.request.build_opener(OfficialRedirect)


def fetch(url):
    global next_request
    if url != SITE + "robots.txt" and not ROBOTS.can_fetch(AGENT, url):
        raise ValueError("excluded by robots.txt")
    with RATE_LOCK:
        now = time.monotonic()
        interval = max(0, next_request - now)
        next_request = now + interval + REQUEST_INTERVAL
    time.sleep(interval)
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with OPENER.open(request, timeout=16) as response:
        data = response.read(FETCH_LIMIT + 1)
        if len(data) > FETCH_LIMIT:
            raise ValueError("document exceeds the per-file collection limit")
        return canonical(response.url), data


def clean(text):
    return " ".join(text.split())


def check_line(text, public_contact=False):
    if PRIVATE_ROW.search(text) or re.search(r"(?:\d[ .-]?){12,}", text):
        return ""
    if not public_contact:
        text = re.sub(r"[\w.%+-]+@[\w.-]+\.[A-Za-z]{2,}", "", text)
        text = re.sub(r"(?<!\d)(?:\+?91[ .-]?)?[6-9]\d{4}[ .-]?\d{5}(?!\d)", "", text)
    return clean(text)


def add_chunks(sections, heading, blocks, limit=840):
    chunk = []
    length = 0
    for block in blocks:
        pieces = [block] if len(block) <= limit else re.split(r"(?<=[.!?])\s+", block)
        for piece in pieces:
            if length + len(piece) > limit and chunk:
                sections.append({"heading": heading, "text": "\n".join(chunk)})
                chunk, length = [], 0
            chunk.append(piece[:limit])
            length += len(piece) + 1
    if chunk:
        sections.append({"heading": heading, "text": "\n".join(chunk)})


def html_content(url, body):
    soup = BeautifulSoup(body, "html.parser")
    links = {canonical(urljoin(url, a["href"])) for a in soup.select("a[href]")}
    page_id = next((part.partition("page-id-")[2] for part in soup.body.get("class", []) if part.startswith("page-id-")), None) if soup.body else None
    content = soup.select_one(".mec-single-event") or soup.select_one(f".elementor-{page_id}") or soup.select_one(".entry-content, main")
    title = clean(soup.title.get_text(" ", strip=True)).split(" – Mangayarkarasi College")[0] if soup.title else ""
    if url == SITE:
        title = "Mangayarkarasi College of Arts and Science for Women"
    if not content:
        return title, [], links - {None}
    for tag in content.select("script, style, form, nav, .mec-event-export-module, [aria-hidden=true]"):
        tag.decompose()
    sections, lines, seen = [], [], set()
    heading = title
    for tag in content.select("h1,h2,h3,h4,h5,h6,p,li,tr,figcaption,.mec-single-event-date,.mec-single-event-time"):
        if tag.find_parent(["li", "tr"]):
            continue
        if tag.name == "tr":
            text = " | ".join(clean(cell.get_text(" ", strip=True)) for cell in tag.find_all(["td", "th"], recursive=False))
        else:
            text = clean(tag.get_text(" ", strip=True))
        text = check_line(text, public_contact=url == SITE + "contact/")
        if not text or text in seen or text in {"No Events", "Expired!", "VIEW", "Date", "Time", "Read More"}:
            continue
        seen.add(text)
        if re.fullmatch("h[1-6]", tag.name) and not tag.get("class", []) == ["mec-date"]:
            add_chunks(sections, heading, lines)
            heading, lines = text, []
        elif len(text) >= 16:
            lines.append(text)
    add_chunks(sections, heading, lines)
    return title, sections, links - {None}


def pdf_content(url, body):
    process = subprocess.run(["pdftotext", "-layout", "-", "-"], input=body, capture_output=True, check=True, timeout=35)
    title = re.sub(r"[_-]+", " ", unquote(urlsplit(url).path.rsplit("/", 1)[-1]).removesuffix(".pdf"))
    sections = []
    for number, page in enumerate(process.stdout.decode("utf-8", "replace").split("\f"), 1):
        if re.search(r"\b(?:bank details|student(?:s)? list|register no\.?\s+name|roll no\.?\s+name)\b", page, re.I):
            continue
        lines = [check_line(line) for line in page.splitlines()]
        lines = [line for line in lines if len(line) >= 28]
        start = len(sections)
        add_chunks(sections, f"{title}, page {number}", lines)
        for block in sections[start:]:
            block["page"] = number
    return title, sections, set()


def collect(url):
    try:
        resolved, body = fetch(url)
        if body.startswith(b"%PDF-"):
            title, sections, links = pdf_content(resolved, body)
            kind = "pdf"
        else:
            title, sections, links = html_content(resolved, body)
            kind = "html"
        row = {"url": resolved, "title": title, "kind": kind, "sections": sections}
        return row, links, "collected" if sections else "no extractable institutional text"
    except (OSError, ValueError, subprocess.SubprocessError) as err:
        return None, set(), f"{type(err).__name__}: {err}"


def sitemap_pages():
    _, content = fetch(SITE + "wp-sitemap.xml")
    maps = [el.text for el in ET.fromstring(content).findall(".//{*}loc")]
    pages, events = set(), set()
    for url in maps:
        if not canonical(url) or not re.search(r"wp-sitemap-posts-(?:page|mec-events)-\d+\.xml$", url):
            continue
        _, content = fetch(url)
        destinations = {canonical(el.text) for el in ET.fromstring(content).findall(".//{*}loc")}
        (events if "mec-events" in url else pages).update(destinations - {None})
    return pages, events


def run(output):
    _, robots_text = fetch(SITE + "robots.txt")
    ROBOTS.parse(robots_text.decode().splitlines())
    pages, events = sitemap_pages()
    seen, content_hashes, linked = set(), set(), set()
    inventory = []
    output.mkdir(parents=True, exist_ok=True)

    with (output / "college-corpus.jsonl.part").open("w", encoding="utf-8") as corpus, ThreadPoolExecutor(max_workers=8) as pool:
        def batch(urls, label):
            urls = sorted(set(urls) - seen)
            print(f"Collecting {len(urls)} {label}", flush=True)
            for index, (url, result) in enumerate(zip(urls, pool.map(collect, urls)), 1):
                seen.add(url)
                row, links, status = result
                linked.update(links)
                if row and row["sections"]:
                    digest = hashlib.sha256(json.dumps(row["sections"], sort_keys=True).encode()).hexdigest()
                    if digest not in content_hashes:
                        content_hashes.add(digest)
                        corpus.write(json.dumps(row, ensure_ascii=False) + "\n")
                        corpus.flush()
                    else:
                        status = "duplicate content"
                inventory.append({"requested_url": url, "url": row["url"] if row else None, "status": status})
                if index % 50 == 0 or index == len(urls):
                    print(f"{label}: {index}/{len(urls)} checked, {len(content_hashes)} unique sources saved", flush=True)

        batch(pages | {SITE}, "institutional pages")
        batch(events, "event pages")
        html = {url for url in linked if urlsplit(url).path.endswith("/") and url not in seen and "/wp-content/" not in url}
        batch(html, "additional public pages linked by the college")
        pdfs = {url for url in linked if urlsplit(url).path.lower().endswith(".pdf") and DOCUMENT_TOPICS.search(unquote(urlsplit(url).path))}
        batch(pdfs, "institutional reports and policies")

    (output / "college-corpus.jsonl.part").replace(output / "college-corpus.jsonl")
    (output / "source-inventory.json").write_text(json.dumps(inventory, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Saved {len(content_hashes)} sources out of {len(inventory)} checked URLs", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "data")
    run(parser.parse_args().output)
