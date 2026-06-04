# 📄 AI-Powered Resume Screening System

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Hugging%20Face%20Spaces-yellow)](https://huggingface.co/spaces/chandimabandara/Resume-Screening-System)
[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Model](https://img.shields.io/badge/Model-Qwen%202.5%207B%20Instruct-orange)](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct)
[![Gradio](https://img.shields.io/badge/UI-Gradio-brightgreen)](https://gradio.app/)

An intelligent, RAG-based recruitment tool that automates the candidate evaluation process. This system extracts text from uploaded PDF resumes, actively scrapes embedded portfolio links (like GitHub), and leverages an instruct-tuned Large Language Model to score the candidate against specific job requirements — all through a polished, interactive web dashboard.

## 🚀 Live Demo

Try the application live on Hugging Face Spaces: **[Resume Screening System](https://huggingface.co/spaces/chandimabandara/Resume-Screening-System)**

## ✨ Core Features

* **Intelligent PDF Parsing:** Accurately extracts complex layouts and text from candidate CVs using `pdfplumber` (truncated to 4000 characters for efficient processing).
* **Automated Portfolio Scraping:** Detects embedded hyperlinks (GitHub, personal websites, LinkedIn) via `PyPDF2` annotation extraction and scrapes live project data from up to 3 links using `BeautifulSoup` to verify candidate claims.
* **Context-Aware AI Evaluation:** Uses **Qwen 2.5 7B Instruct** via the Hugging Face Serverless Inference API to analyze the combined CV text and scraped web data against custom job requirements.
* **Structured Output & Visual Scoring:** Generates a strict, plain-text evaluation including:
  - 💡 Executive Summary (2-3 sentences)
  - 🎯 Interactive Gauge Chart for match percentage (color-coded: green/yellow/red)
  - 📊 Evaluation Breakdown Bar Chart (strengths vs gaps vs red flags)
  - ✅ Verified Strengths with sources
  - ⚠️ Critical Gaps
  - 📁 Portfolio Assessment
  - 🚩 Red Flags
  - 🔍 Missed Talent Check
  - 💼 Hiring Recommendation
* **Bias Reduction:** Instruct-tuned prompt engineering ensures candidates are scored strictly on verified skills rather than CV formatting or keyword stuffing.

## 🖥️ Screenshots

The application features a premium dark-themed dashboard with:
- Glassmorphic card layouts with subtle indigo border highlights
- Interactive Plotly gauge and bar charts
- Real-time progress indicators during screening
- Custom Google Fonts (Outfit + JetBrains Mono)

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| **Language** | Python 3.9+ |
| **Web Framework** | Gradio 4.0+ with custom CSS |
| **Document Processing** | `pdfplumber`, `PyPDF2` |
| **Web Scraping** | `BeautifulSoup4`, `requests` |
| **AI Engine** | Hugging Face Serverless Inference API |
| **Model** | `Qwen/Qwen2.5-7B-Instruct` |
| **Data Visualization** | Plotly (interactive gauge + bar charts) |
| **Regex Processing** | Python `re` module for structured output parsing |
| **Deployment** | Hugging Face Spaces |

## 📁 Project Structure

```
Resume-Screening-System/
├── Resume_Screening_System.ipynb   # Original Colab notebook (reference)
├── README.md                       # This file
│
└── resume_screener/                # Deployable Gradio application
    ├── app.py                      # Main Gradio app (UI + charts + logic)
    ├── screener.py                 # Backend: PDF parse, web scrape, HF API call
    ├── requirements.txt            # All pip dependencies
    ├── README.md                   # HF Spaces config header + usage instructions
    └── .env.example                # HF_TOKEN variable template
```

## 💻 Local Installation

To run this project on your local machine, follow these steps:

### 1. Clone the Repository

```bash
git clone https://github.com/chandimacbbandara/Resume-Screening-System.git
cd Resume-Screening-System/resume_screener
```

### 2. Create a Virtual Environment (Recommended)

```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
# venv\Scripts\activate         # Windows
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Your Hugging Face Token

Create a `.env` file from the template:

```bash
cp .env.example .env
```

Edit `.env` and paste your Hugging Face Access Token:

```env
HF_TOKEN=hf_your_secret_token_here
```

> 💡 You can create a token at [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) — a **Read** token is sufficient.

### 5. Run the Application

```bash
python app.py
```

Open the URL printed in the terminal (usually `http://127.0.0.1:7860`) in your web browser.

## ☁️ Hugging Face Spaces Deployment

The `resume_screener/` directory is designed for direct deployment to Hugging Face Spaces:

1. Create a new **Gradio** Space on [huggingface.co/new-space](https://huggingface.co/new-space).
2. Push the contents of `resume_screener/` to the Space's repository.
3. In the Space **Settings** → **Variables and secrets**, add a secret:
   - **Key:** `HF_TOKEN`
   - **Value:** Your Hugging Face Access Token
4. The Space will automatically build and deploy.

## 🔧 How It Works

```mermaid
graph LR
    A[📄 Upload PDF CV] --> B[Extract Text via pdfplumber]
    A --> C[Extract Links via PyPDF2]
    C --> D[Scrape up to 3 URLs via BeautifulSoup]
    B --> E[Combine CV Text + Web Data]
    D --> E
    E --> F[Send to Qwen 2.5 7B via HF API]
    F --> G[Parse Structured Response via Regex]
    G --> H[🎯 Gauge Chart + 📊 Breakdown + 📝 Report]
```

1. **PDF Upload** — User uploads a candidate CV in PDF format.
2. **Text Extraction** — `pdfplumber` extracts the visible text (first 4000 characters).
3. **Link Discovery** — `PyPDF2` scans annotations for embedded hyperlinks.
4. **Web Scraping** — The first 3 unique links are fetched with spoofed User-Agent headers and parsed via `BeautifulSoup` (1000 chars per site).
5. **AI Evaluation** — The combined context is sent to `Qwen/Qwen2.5-7B-Instruct` with a structured prompt forcing plain-text headings.
6. **Response Parsing** — Regex extracts `MATCH_PERCENTAGE`, `CONFIDENCE_LEVEL`, bullet lists, and section blocks.
7. **Visualization** — Results are rendered as an interactive Plotly gauge chart, a horizontal bar chart breakdown, and a clean, emoji-labeled evaluation report.

## 📊 AI Output Format

The LLM prompt enforces this exact structure (plain text, no JSON, no code):

```
SUMMARY:                  → 2-3 sentence candidate overview
MATCH_PERCENTAGE:         → Integer 0-100
CONFIDENCE_LEVEL:         → HIGH / MEDIUM / LOW
VERIFIED_STRENGTHS:       → Bullet list with sources
CRITICAL_GAPS:            → Bullet list or NONE
PORTFOLIO_ASSESSMENT:     → Quality evaluation of scraped data
RED_FLAGS:                → Bullet list or NONE
MISSED_TALENT_CHECK:      → Risk of underscoring analysis
HIRING_RECOMMENDATION:    → One actionable sentence
```

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📜 License

This project is open source and available under the [MIT License](LICENSE).

## 👤 Author

**Chandima Bandara**
- GitHub: [@chandimacbbandara](https://github.com/chandimacbbandara)
- Hugging Face: [@chandimabandara](https://huggingface.co/chandimabandara)
