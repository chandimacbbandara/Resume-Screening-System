import os
import re
import PyPDF2
import pdfplumber
import requests
from bs4 import BeautifulSoup
from huggingface_hub import InferenceClient
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def get_links_from_pdf(pdf_path):
    """Finds all clickable URLs embedded in the PDF."""
    links = []
    try:
        reader = PyPDF2.PdfReader(pdf_path)
        for page in reader.pages:
            if "/Annots" in page:
                for annot in page["/Annots"]:
                    annot_obj = annot.get_object()
                    if "/A" in annot_obj and "/URI" in annot_obj["/A"]:
                        links.append(annot_obj["/A"]["/URI"])
        return list(set(links))
    except Exception as e:
        print(f"Warning: Could not extract links: {e}")
        return []

def scrape_website_text(url):
    """Visits a URL and extracts the visible text."""
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        response = requests.get(url, headers=headers, timeout=5)
        if response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            text = soup.get_text(separator=' ', strip=True)
            return text[:1500]
        return "Could not access website (Blocked or offline)."
    except Exception:
        return "Failed to load URL."

def _extract_section(raw, header, next_headers):
    """Extract text between a header and the next known header."""
    pattern = rf'{header}:\s*(.*?)(?=(?:' + '|'.join(rf'\n{h}:' for h in next_headers) + r')|\Z)'
    m = re.search(pattern, raw, re.DOTALL | re.IGNORECASE)
    if m:
        return m.group(1).strip()
    return ""

def _extract_bullet_list(text):
    """Parse bullet list items from a text block."""
    items = re.findall(r'[-•]\s*(.+)', text)
    return [item.strip() for item in items if item.strip() and item.strip().upper() != "NONE"]

def evaluate_candidate(pdf_path, job_title, requirements, progress_callback=None):
    """The main pipeline: Read CV -> Find Links -> Scrape Web -> AI Evaluation"""
    try:
        # --- PART A: Extract CV Text ---
        if progress_callback:
            progress_callback(0.1, "📄 Extracting text from CV PDF...")

        cv_text = ""
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    if page.extract_text():
                        cv_text += page.extract_text() + "\n"
        except Exception as e:
            return _error_result(f"Error opening or reading PDF file: {str(e)}")

        if not cv_text.strip():
            return _error_result("The uploaded PDF appears to be empty or contains no readable text.")

        cv_text = cv_text[:4000]

        # --- PART B: Scrape Websites ---
        if progress_callback:
            progress_callback(0.3, "🔗 Extracting portfolio and external links...")
        links = get_links_from_pdf(pdf_path)

        web_context = ""
        if links:
            if progress_callback:
                progress_callback(0.4, f"🌐 Scraping content from {min(len(links), 3)} external links...")
            for link in links[:3]:
                scraped_data = scrape_website_text(link)
                web_context += f"\n--- Data from {link} ---\n{scraped_data[:1000]}\n"
        else:
            web_context = "No links found in the CV."

        # --- PART C: The AI Prompt ---
        system_prompt = f"""
You are an expert technical recruiter embedded within a hiring company. Your evaluation directly determines whether a candidate advances or is rejected.

ROLE        : {job_title}
REQUIREMENTS: {requirements}

[ CV TEXT ]
{cv_text}

[ VERIFIED PORTFOLIO & PROJECT DATA ]
{web_context}

WARNING: DO NOT OUTPUT JSON. DO NOT WRITE CODE. DO NOT ADD ANY CONVERSATIONAL GREETINGS.
ONLY OUTPUT THE HEADINGS BELOW IN PLAIN TEXT.

SUMMARY:
[2-3 sentences outlining the candidate and your overall signal]

MATCH_PERCENTAGE:
[Integer 0-100 only]

CONFIDENCE_LEVEL:
[HIGH / MEDIUM / LOW based on portfolio verification]

VERIFIED_STRENGTHS:
- [Strength with source]

CRITICAL_GAPS:
- [Missing requirement, or write NONE]

PORTFOLIO_ASSESSMENT:
[Evaluate the quality of the scraped portfolio data, or note if unverified]

RED_FLAGS:
- [Specific inconsistency, or write NONE]

MISSED_TALENT_CHECK:
[Is there a risk of underscoring due to CV presentation? Explain briefly.]

HIRING_RECOMMENDATION:
[One clear, actionable sentence for the hiring manager.]
"""

        # --- PART D: Call AI ---
        if progress_callback:
            progress_callback(0.7, "🤖 Sending CV & web data to Qwen-2.5-7B via Hugging Face API...")

        hf_token = os.getenv("HF_TOKEN")
        if not hf_token:
            return _error_result("HF_TOKEN is missing. Please configure the HF_TOKEN environment variable in your Hugging Face Space Settings or .env file.")

        client = InferenceClient(api_key=hf_token)
        messages = [{'role': 'user', 'content': system_prompt}]

        completion = client.chat.completions.create(
            model="Qwen/Qwen2.5-7B-Instruct",
            messages=messages,
            max_tokens=2048,
            temperature=0.1
        )
        raw_output = completion.choices[0].message.content

        if progress_callback:
            progress_callback(0.9, "📊 Parsing AI evaluation response...")

        # --- PART E: Parse structured sections ---
        all_headers = ["SUMMARY", "MATCH_PERCENTAGE", "CONFIDENCE_LEVEL", "VERIFIED_STRENGTHS",
                        "CRITICAL_GAPS", "PORTFOLIO_ASSESSMENT", "RED_FLAGS",
                        "MISSED_TALENT_CHECK", "HIRING_RECOMMENDATION"]

        summary = _extract_section(raw_output, "SUMMARY", all_headers)
        strengths_raw = _extract_section(raw_output, "VERIFIED_STRENGTHS", all_headers)
        gaps_raw = _extract_section(raw_output, "CRITICAL_GAPS", all_headers)
        portfolio = _extract_section(raw_output, "PORTFOLIO_ASSESSMENT", all_headers)
        red_flags_raw = _extract_section(raw_output, "RED_FLAGS", all_headers)
        missed_talent = _extract_section(raw_output, "MISSED_TALENT_CHECK", all_headers)
        recommendation = _extract_section(raw_output, "HIRING_RECOMMENDATION", all_headers)

        strengths = _extract_bullet_list(strengths_raw)
        gaps = _extract_bullet_list(gaps_raw)
        red_flags = _extract_bullet_list(red_flags_raw)

        # Match percentage
        pct_match = re.search(r'MATCH_PERCENTAGE:\s*(\d+)', raw_output, re.IGNORECASE)
        match_pct = 0
        if pct_match:
            try:
                match_pct = int(pct_match.group(1))
                match_pct = max(0, min(100, match_pct))
            except ValueError:
                pass

        # Confidence level
        conf_match = re.search(r'CONFIDENCE_LEVEL:\s*(HIGH|MEDIUM|LOW)', raw_output, re.IGNORECASE)
        confidence = "LOW"
        if conf_match:
            confidence = conf_match.group(1).upper()

        # Visual bar
        filled_blocks = int(match_pct / 5)
        empty_blocks = 20 - filled_blocks
        bar_graph = "█" * filled_blocks + "░" * empty_blocks
        bar_display = f"[{bar_graph}] {match_pct}%"

        # Build a clean evaluation text (without summary, match %, confidence - they have their own UI)
        clean_sections = []
        if strengths:
            clean_sections.append("✅ VERIFIED STRENGTHS:")
            for s in strengths:
                clean_sections.append(f"  • {s}")

        if gaps:
            clean_sections.append("\n⚠️ CRITICAL GAPS:")
            for g in gaps:
                clean_sections.append(f"  • {g}")
        else:
            clean_sections.append("\n⚠️ CRITICAL GAPS:\n  • None identified")

        if portfolio:
            clean_sections.append(f"\n📁 PORTFOLIO ASSESSMENT:\n  {portfolio}")

        if red_flags:
            clean_sections.append("\n🚩 RED FLAGS:")
            for r in red_flags:
                clean_sections.append(f"  • {r}")
        else:
            clean_sections.append("\n🚩 RED FLAGS:\n  • None identified")

        if missed_talent:
            clean_sections.append(f"\n🔍 MISSED TALENT CHECK:\n  {missed_talent}")

        if recommendation:
            clean_sections.append(f"\n💼 HIRING RECOMMENDATION:\n  {recommendation}")

        clean_eval = "\n".join(clean_sections)

        if progress_callback:
            progress_callback(1.0, "✅ Screening complete!")

        return {
            "match_pct": match_pct,
            "confidence": confidence,
            "bar": bar_display,
            "summary": summary,
            "strengths": strengths,
            "gaps": gaps,
            "red_flags": red_flags,
            "clean_eval": clean_eval,
            "error": None
        }

    except Exception as e:
        err_msg = str(e)
        if "401" in err_msg or "token" in err_msg.lower() or "api_key" in err_msg.lower():
            err_msg = "Invalid or unauthorized Hugging Face token. Please check that your HF_TOKEN is correct and has access."
        return _error_result(f"Evaluation failed: {err_msg}")


def _error_result(msg):
    """Return a standardized error result dict."""
    return {
        "match_pct": 0,
        "confidence": "LOW",
        "bar": "[░░░░░░░░░░░░░░░░░░░░] 0%",
        "summary": "",
        "strengths": [],
        "gaps": [],
        "red_flags": [],
        "clean_eval": "",
        "error": msg
    }
