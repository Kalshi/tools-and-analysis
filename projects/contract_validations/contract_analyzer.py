#!/usr/bin/env python3
"""
Kalshi PDF Analyzer - Minimal Final
-------------------------------------
 - Analyzes PDF contracts in a local directory.
 - Extracts text and computes various metrics.
 - Calculates an overall suspicion score based on keywords, formatting,
   missing sections, explicit language, word count anomalies, and more.
 - Uses a progress bar to show analysis progress.
 - Parallelizes analysis using 10 worker threads.
"""

import os
import re
from typing import List, Dict
import PyPDF2
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed

# ----------- CONFIG ------------
PDF_DIR = os.path.join(os.path.dirname(__file__), "pdfs")
MAX_PDFS = 8000               # Process up to 8000 PDFs
MAX_DISPLAY = 50              # Display top/bottom 50 results per metric
SPECIAL_CHAR_MIN_THRESHOLD = 30  # Only count special characters above this threshold

# Keywords and sections to search for
SUSPICIOUS_KEYWORDS = ["Dear", "CFTC", "KalshiEX"]
REQUIRED_SECTIONS = [
    "Underlying:",
    "Instructions:",
    "Source Agency:",
    "Type:",
    "Issuance:",
    "Payout Criterion:",
    "Minimum Tick:",
    "Position Accountability Level:",
    "Last Trading Date:",
    "Settlement Date:",
    "Expiration Date:",
    "Expiration time:",
    "Settlement Value:"
]
EXPLICIT_WORDS = ["damn", "hell", "f***", "shit", "bitch"]

# Regex patterns for contact info detection
EMAIL_REGEX = r"[a-zA-Z0-9+_.-]+@[a-zA-Z0-9.-]+"
PHONE_REGEX = r"\b\d{3}[-.\s]??\d{3}[-.\s]??\d{4}\b"

# Word count boundaries
MIN_WORD_COUNT = 10
MAX_WORD_COUNT = 10000

# ----------- FUNCTIONS ------------

def extract_pdf_text(pdf_path: str) -> str:
    """
    Extract text from a PDF file using PyPDF2.
    """
    text = []
    try:
        with open(pdf_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
    except Exception as ex:
        print(f"Error extracting text from {pdf_path}: {ex}")
    return "\n".join(text)

def count_suspicious_keywords(text: str) -> int:
    """
    Count occurrences of suspicious keywords (case-insensitive).
    """
    lower_text = text.lower()
    return sum(lower_text.count(kw.lower()) for kw in SUSPICIOUS_KEYWORDS)

def count_special_characters(text: str) -> int:
    """
    Count characters outside the ASCII printable range (32-126),
    excluding common whitespace.
    """
    return sum(1 for ch in text if not (32 <= ord(ch) <= 126 or ch in "\n\r\t"))

def check_required_sections(text: str) -> List[str]:
    """
    Return a list of missing required sections.
    """
    lower_text = text.lower()
    missing = [section.rstrip(":") for section in REQUIRED_SECTIONS if section.lower() not in lower_text]
    return missing

def count_explicit_words(text: str) -> int:
    """
    Count occurrences of explicit words (case-insensitive).
    """
    lower_text = text.lower()
    return sum(lower_text.count(word.lower()) for word in EXPLICIT_WORDS)

def detect_contact_info(text: str) -> Dict[str, List[str]]:
    """
    Detect email addresses and phone numbers.
    """
    emails = re.findall(EMAIL_REGEX, text)
    phones = re.findall(PHONE_REGEX, text)
    return {"emails": emails, "phones": phones}

def check_word_count(text: str) -> int:
    """
    Return the word count.
    """
    return len(text.split())

def check_bias(text: str) -> float:
    """
    Placeholder for bias detection.
    """
    return 0.0

def analyze_pdf(pdf_path: str) -> Dict:
    """
    Analyze a single PDF and compute metrics and a suspicion score.
    """
    text = extract_pdf_text(pdf_path)
    word_count = check_word_count(text)
    suspicious_keyword_count = count_suspicious_keywords(text)
    special_char_count = count_special_characters(text)
    effective_special_char = max(0, special_char_count - SPECIAL_CHAR_MIN_THRESHOLD)
    missing_sections = check_required_sections(text)
    explicit_word_count = count_explicit_words(text)
    contact_info = detect_contact_info(text)
    bias_score = check_bias(text)

    suspicion_score = (
        suspicious_keyword_count * 2 +
        explicit_word_count * 1.5 +
        len(missing_sections) * 3 +
        effective_special_char / 100.0 +
        bias_score * 5
    )
    if word_count < MIN_WORD_COUNT:
        suspicion_score += 5
    if word_count > MAX_WORD_COUNT:
        suspicion_score += 2

    return {
        "pdf_path": pdf_path,
        "word_count": word_count,
        "suspicious_keyword_count": suspicious_keyword_count,
        "special_char_count": special_char_count,
        "effective_special_char": effective_special_char,
        "missing_sections": missing_sections,
        "explicit_word_count": explicit_word_count,
        "contact_info": contact_info,
        "bias_score": bias_score,
        "suspicion_score": suspicion_score,
    }

def print_top_results(results: List[Dict], key, title: str, display_func=None):
    """
    Print the top MAX_DISPLAY results for a given metric (sorted in descending order).
    """
    if display_func is None:
        display_func = lambda r: r[key]
    sorted_results = sorted(results, key=lambda r: r[key] if not callable(key) else key(r), reverse=True)
    top_results = sorted_results[:MAX_DISPLAY]
    print(f"\n===== Top {len(top_results)} by {title} =====")
    for r in top_results:
        if title == "Missing Sections":
            print(f"{r['pdf_path']} -> {len(r['missing_sections'])} missing: {r['missing_sections']}")
        else:
            print(f"{r['pdf_path']} -> {display_func(r)}")

def print_bottom_results(results: List[Dict], key, title: str, display_func=None):
    """
    Print the bottom MAX_DISPLAY results for a given metric (sorted in ascending order).
    """
    if display_func is None:
        display_func = lambda r: r[key]
    sorted_results = sorted(results, key=lambda r: r[key] if not callable(key) else key(r))
    bottom_results = sorted_results[:MAX_DISPLAY]
    print(f"\n===== Bottom {len(bottom_results)} by {title} =====")
    for r in bottom_results:
        print(f"{r['pdf_path']} -> {display_func(r)}")

# ----------- MAIN ------------

def main():
    if not os.path.exists(PDF_DIR):
        print("No PDFs found. Please run the downloader script first.")
        return

    pdf_files = [os.path.join(PDF_DIR, f) for f in os.listdir(PDF_DIR) if f.lower().endswith(".pdf")]
    pdf_files = pdf_files[:MAX_PDFS]
    
    results = []
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(analyze_pdf, pdf) for pdf in pdf_files]
        for future in tqdm(as_completed(futures), total=len(futures), desc="Analyzing PDFs"):
            try:
                results.append(future.result())
            except Exception as ex:
                print(f"Error processing a PDF: {ex}")

    # Print overall suspicion score first, then other top results.
    print_top_results(results, "suspicion_score", "Overall Suspicion Score")
    print_top_results(results, "word_count", "Word Count")
    print_top_results(results, "suspicious_keyword_count", "Suspicious Keywords")
    print_top_results(results, "explicit_word_count", "Explicit Words")
    print_top_results(results, "special_char_count", "Special Characters")
    print_top_results(results, lambda r: len(r["missing_sections"]), "Missing Sections",
                      display_func=lambda r: f"{len(r['missing_sections'])} missing: {r['missing_sections']}")
    print_top_results(results, "bias_score", "Bias Score")
    
    # Also print the bottom 50 by word count.
    print_bottom_results(results, "word_count", "Word Count (Lowest)")

if __name__ == "__main__":
    main()
