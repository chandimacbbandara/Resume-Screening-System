---
title: Resume Screening System
emoji: 📄
colorFrom: blue
colorTo: purple
sdk: gradio
sdk_version: 6.16.0
app_file: app.py
pinned: false
---

# AI-Powered Resume Screening System

This repository provides a local-running and Hugging Face Spaces-ready Resume Screening System. The application analyzes PDF CVs against specified job descriptions, extracts hyperlinks embedded within the PDF, scrapes contents from those links (GitHub, portfolios, personal sites), and sends the compiled context to a local or remote Ollama large language model for structured matching.

## Features

1. **Text Extraction**: Uses `pdfplumber` to extract plain text from uploaded PDF CVs (truncated to 4000 characters).
2. **Hyperlink Scanning**: Uses `PyPDF2` to read embedded URL annotations from the PDF structure.
3. **Web Scraping**: Spoofs User-Agent and visits the first 3 links using `requests` and `BeautifulSoup` (truncates page contents to 1000 characters per URL).
4. **Local/Remote LLM Analysis**: Sends context to the `hf.co/Qwen/Qwen2.5-7B-Instruct-GGUF` model via Ollama.
5. **Gradio UI**: Modern layout built with `gradio>=4.0.0` and the Soft theme.

---

## Local Setup Instructions

Follow these steps to run the application locally on your machine.

### 1. Install Ollama
Download and install Ollama from [ollama.com](https://ollama.com/).

### 2. Pull the Model
Download the specified Qwen model directly from Hugging Face:
```bash
ollama pull hf.co/Qwen/Qwen2.5-7B-Instruct-GGUF
```

### 3. Clone and Install Dependencies
Navigate to the project directory and install the python dependencies:
```bash
cd resume_screener/
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file from the example:
```bash
cp .env.example .env
```
Ensure `OLLAMA_HOST` is configured (default is `http://localhost:11434` for local installations).

### 5. Run the Application
Launch the Gradio server:
```bash
python app.py
```
Open the URL printed in the terminal (usually `http://127.0.0.1:7860`) in your web browser.

---

## Hugging Face Spaces Deployment

Since Hugging Face Spaces do not run the Ollama service locally:
1. Deploy this folder as a Gradio Space on Hugging Face.
2. Spin up an external Ollama instance or server (e.g., hosted on RunPod, AWS, or your home lab) with the model `hf.co/Qwen/Qwen2.5-7B-Instruct-GGUF`.
3. In the Settings tab of your HF Space, add a new **Repository Secret** or **Environment Variable**:
   * **Key**: `OLLAMA_HOST`
   * **Value**: The public URL of your external Ollama server (e.g., `http://YOUR_EXTERNAL_IP:11434`).
4. Restart the Space. The warning banner will update to indicate a successful host configuration.