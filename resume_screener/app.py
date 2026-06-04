import os
import gradio as gr
import plotly.graph_objects as go
from dotenv import load_dotenv
from screener import evaluate_candidate

# Load environment variables
load_dotenv()

# Check HF_TOKEN configuration
hf_token = os.getenv("HF_TOKEN")

# Create a styled status banner depending on HF_TOKEN setup
if hf_token:
    warning_html = """
    <div class="banner-success">
        <span class="banner-icon">⚡</span>
        <div class="banner-content">
            <h4>Connected to Hugging Face Cloud</h4>
            <p>Authorized — using cloud-hosted <code>Qwen/Qwen2.5-7B-Instruct</code> for candidate evaluations.</p>
        </div>
    </div>
    """
else:
    warning_html = """
    <div class="banner-error">
        <span class="banner-icon">⚠️</span>
        <div class="banner-content">
            <h4>Hugging Face Token (HF_TOKEN) Not Configured</h4>
            <p>Go to Space <strong>Settings</strong> → <strong>Variables and secrets</strong> → add secret <code>HF_TOKEN</code> with your HF Access Token → restart.</p>
        </div>
    </div>
    """

# Custom CSS
custom_css = """
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;700&display=swap');

body, .gradio-container {
    font-family: 'Outfit', -apple-system, sans-serif !important;
    background-color: #0b0f19 !important;
    color: #f8fafc !important;
}

.title-container {
    background: linear-gradient(135deg, rgba(30, 27, 75, 0.45) 0%, rgba(17, 24, 39, 0.45) 100%) !important;
    border: 1px solid rgba(99, 102, 241, 0.15) !important;
    border-radius: 16px !important;
    padding: 30px !important;
    margin-bottom: 25px !important;
    box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.5) !important;
    backdrop-filter: blur(16px);
    text-align: center;
}
.title-header {
    display: flex; align-items: center; justify-content: center; gap: 15px; margin-bottom: 10px;
}
.title-icon { font-size: 3em !important; filter: drop-shadow(0 0 12px rgba(99, 102, 241, 0.6)); }
.title-header h1 {
    background: linear-gradient(to right, #c7d2fe, #a5b4fc, #818cf8, #6366f1) !important;
    -webkit-background-clip: text !important; -webkit-text-fill-color: transparent !important;
    font-size: 2.8em !important; font-weight: 800 !important; letter-spacing: -0.03em !important; margin: 0 !important;
}
.title-desc { color: #94a3b8 !important; font-size: 1.15em !important; font-weight: 300 !important; max-width: 800px; margin: 0 auto !important; line-height: 1.5; }

/* Banners */
.banner-success {
    background: rgba(16, 185, 129, 0.08) !important; border: 1px solid rgba(16, 185, 129, 0.25) !important;
    padding: 16px !important; margin-bottom: 25px !important; border-radius: 12px !important;
    display: flex !important; align-items: center !important; gap: 16px !important;
}
.banner-error {
    background: rgba(239, 68, 68, 0.08) !important; border: 1px solid rgba(239, 68, 68, 0.25) !important;
    padding: 16px !important; margin-bottom: 25px !important; border-radius: 12px !important;
    display: flex !important; align-items: center !important; gap: 16px !important;
}
.banner-icon { font-size: 1.6em !important; }
.banner-content h4 { margin: 0 0 4px 0 !important; font-weight: 600 !important; font-size: 1.05em !important; }
.banner-success .banner-content h4 { color: #34d399 !important; }
.banner-error .banner-content h4 { color: #f87171 !important; }
.banner-content p { margin: 0 !important; font-size: 0.9em !important; line-height: 1.4 !important; }
.banner-success .banner-content p { color: #a7f3d0 !important; }
.banner-error .banner-content p { color: #fca5a5 !important; }

/* Columns */
.input-column, .output-column {
    background: rgba(17, 24, 39, 0.5) !important; backdrop-filter: blur(12px) !important;
    border: 1px solid rgba(255, 255, 255, 0.06) !important; border-radius: 16px !important;
    padding: 25px !important; box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.25) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}
.input-column:hover, .output-column:hover {
    border-color: rgba(99, 102, 241, 0.25) !important;
    box-shadow: 0 8px 32px 0 rgba(99, 102, 241, 0.08) !important;
}
.section-title {
    font-size: 1.35em !important; font-weight: 700 !important; color: #a5b4fc !important;
    margin-bottom: 20px !important; border-bottom: 1px solid rgba(255, 255, 255, 0.08) !important; padding-bottom: 10px !important;
}

/* Inputs */
textarea, input[type="text"] {
    background-color: rgba(15, 23, 42, 0.45) !important; border: 1px solid rgba(255, 255, 255, 0.1) !important;
    color: #f8fafc !important; border-radius: 10px !important; transition: all 0.2s ease !important;
}
textarea:focus, input[type="text"]:focus {
    border-color: #6366f1 !important; box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.2) !important;
}

/* Button */
.btn-primary {
    background: linear-gradient(135deg, #6366f1 0%, #4f46e5 100%) !important;
    border: none !important; color: white !important; font-weight: 600 !important; font-size: 1.1em !important;
    padding: 12px 24px !important; border-radius: 10px !important;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.35) !important;
    transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
}
.btn-primary:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.55) !important;
    background: linear-gradient(135deg, #4f46e5 0%, #4338ca 100%) !important;
}

/* Summary box */
.summary-output textarea {
    font-family: 'Outfit', sans-serif !important; font-size: 1.1em !important; font-weight: 500 !important;
    line-height: 1.55 !important; color: #93c5fd !important; background-color: rgba(15, 23, 42, 0.6) !important;
    border: 1px solid rgba(96, 165, 250, 0.2) !important; border-radius: 10px !important;
}

/* Evaluation box */
.output-evaluation textarea {
    font-family: 'Outfit', sans-serif !important; font-size: 1.0em !important; line-height: 1.65 !important;
    background-color: rgba(15, 23, 42, 0.6) !important; border: 1px solid rgba(255, 255, 255, 0.08) !important;
    color: #cbd5e1 !important; border-radius: 10px !important;
}

/* Examples */
.examples-title {
    margin-top: 40px !important; border-top: 1px solid rgba(255, 255, 255, 0.08) !important;
    padding-top: 25px !important; color: #818cf8 !important; font-weight: 700 !important; font-size: 1.4em !important;
}
"""


def create_gauge_chart(match_pct):
    """Create an interactive Plotly gauge chart for the match percentage."""
    if match_pct >= 75:
        bar_color = "#34d399"
        level = "Strong Match"
    elif match_pct >= 50:
        bar_color = "#fbbf24"
        level = "Moderate Match"
    else:
        bar_color = "#f87171"
        level = "Weak Match"

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=match_pct,
        number={"suffix": "%", "font": {"size": 52, "color": "#f8fafc", "family": "Outfit"}},
        title={"text": level, "font": {"size": 18, "color": "#94a3b8", "family": "Outfit"}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 2, "tickcolor": "#334155", "dtick": 25,
                     "tickfont": {"color": "#64748b", "size": 12}},
            "bar": {"color": bar_color, "thickness": 0.75},
            "bgcolor": "#1e293b",
            "borderwidth": 0,
            "steps": [
                {"range": [0, 35], "color": "rgba(239, 68, 68, 0.1)"},
                {"range": [35, 65], "color": "rgba(251, 191, 36, 0.1)"},
                {"range": [65, 100], "color": "rgba(52, 211, 153, 0.1)"},
            ],
            "threshold": {
                "line": {"color": "#f8fafc", "width": 3},
                "thickness": 0.8,
                "value": match_pct
            }
        }
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Outfit"},
        height=280,
        margin={"t": 30, "b": 10, "l": 30, "r": 30}
    )
    return fig


def create_breakdown_chart(strengths, gaps, red_flags):
    """Create an interactive horizontal bar chart showing strengths vs gaps vs red flags."""
    categories = ["Verified Strengths", "Critical Gaps", "Red Flags"]
    values = [len(strengths), len(gaps), len(red_flags)]
    colors = ["#34d399", "#fbbf24", "#f87171"]

    fig = go.Figure()
    for cat, val, color in zip(categories, values, colors):
        fig.add_trace(go.Bar(
            y=[cat],
            x=[val],
            orientation='h',
            marker=dict(
                color=color,
                line=dict(color=color, width=1),
                opacity=0.85
            ),
            text=[f"  {val} item{'s' if val != 1 else ''}"],
            textposition="outside",
            textfont=dict(color="#e2e8f0", size=14, family="Outfit"),
            hovertemplate=f"<b>{cat}</b>: {val}<extra></extra>",
            name=cat
        ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": "Outfit", "color": "#94a3b8"},
        height=200,
        margin={"t": 10, "b": 10, "l": 10, "r": 60},
        xaxis={"visible": False, "range": [0, max(values + [1]) + 2]},
        yaxis={"tickfont": {"size": 14, "color": "#e2e8f0"}, "automargin": True},
        showlegend=False,
        bargap=0.4,
    )
    return fig


def screen_candidate_ui(pdf_file, job_title, job_reqs, progress=gr.Progress()):
    """Gradio handler for screening candidates."""
    empty_gauge = create_gauge_chart(0)
    empty_bar = create_breakdown_chart([], [], [])

    if not pdf_file:
        return (empty_gauge, {"UPLOAD CV": 1.0}, "", empty_bar,
                "⛔ Please upload a candidate CV in PDF format before screening.")
    if not job_title.strip():
        return (empty_gauge, {"INPUT REQUIRED": 1.0}, "", empty_bar,
                "⛔ Please specify the Job Title.")
    if not job_reqs.strip():
        return (empty_gauge, {"INPUT REQUIRED": 1.0}, "", empty_bar,
                "⛔ Please specify the Job Requirements.")

    def pg_cb(pct, desc):
        progress(pct, desc=desc)

    res = evaluate_candidate(
        pdf_path=pdf_file,
        job_title=job_title,
        requirements=job_reqs,
        progress_callback=pg_cb
    )

    if res["error"]:
        return (empty_gauge, {"ERROR": 1.0}, "", empty_bar,
                f"⛔ An error occurred during evaluation:\n\n{res['error']}")

    gauge = create_gauge_chart(res["match_pct"])
    breakdown = create_breakdown_chart(res["strengths"], res["gaps"], res["red_flags"])
    confidence_dict = {res["confidence"]: 1.0}

    return gauge, confidence_dict, res["summary"], breakdown, res["clean_eval"]


# Build UI Layout
with gr.Blocks(theme=gr.themes.Soft(), css=custom_css, title="Resume Screening System") as demo:

    # Header
    with gr.Column(elem_classes=["title-container"]):
        gr.HTML("""
        <div class="title-header">
            <span class="title-icon">📄</span>
            <h1>AI-Powered Resume Screening</h1>
        </div>
        <p class="title-desc">Upload a PDF resume, specify the target job title, and input requirements. The system extracts CV text, scans for online portfolios, fetches live content, and generates a comprehensive match evaluation using Qwen2.5-7B.</p>
        """)

    gr.HTML(warning_html)

    with gr.Row():
        # Left Column — Inputs
        with gr.Column(scale=1, elem_classes=["input-column"]):
            gr.Markdown("### 📋 Candidate & Job Details", elem_classes=["section-title"])
            pdf_input = gr.File(label="Upload Resume (PDF only)", file_types=[".pdf"], type="filepath")
            job_title_input = gr.Textbox(label="Job Title", value="Data Scientist", placeholder="e.g. Data Scientist")
            job_req_input = gr.Textbox(
                label="Job Requirements",
                lines=3,
                placeholder="List key requirements, technologies, and experience needed..."
            )
            submit_btn = gr.Button("🔍 Screen Candidate", variant="primary", elem_classes=["btn-primary"])

        # Right Column — Results
        with gr.Column(scale=1, elem_classes=["output-column"]):
            gr.Markdown("### 📊 Screening Results", elem_classes=["section-title"])

            with gr.Row():
                with gr.Column(scale=2):
                    gauge_output = gr.Plot(label="Match Score")
                with gr.Column(scale=1):
                    confidence_output = gr.Label(label="Confidence")

            summary_output = gr.Textbox(label="💡 Candidate Summary", lines=4, interactive=False, elem_classes=["summary-output"])

            breakdown_output = gr.Plot(label="📈 Evaluation Breakdown")

            evaluation_output = gr.Textbox(label="📝 Detailed Evaluation", lines=15, interactive=False, elem_classes=["output-evaluation"])

    # Connect trigger
    submit_btn.click(
        fn=screen_candidate_ui,
        inputs=[pdf_input, job_title_input, job_req_input],
        outputs=[gauge_output, confidence_output, summary_output, breakdown_output, evaluation_output]
    )

    # Examples
    gr.Markdown("### Examples", elem_classes=["examples-title"])
    gr.Examples(
        examples=[
            [
                "Data Scientist",
                "Requires 3+ years of experience in Python, machine learning modeling (scikit-learn, PyTorch), SQL, and deploying models to AWS/GCP. Experience with NLP or LLMs is a plus."
            ],
            [
                "Full Stack Developer",
                "Requires experience in Java, Spring Boot, building web applications with admin dashboards, and implementing strong security and access controls (Spring Security, OAuth2, role-based controls)."
            ],
            [
                "DevOps Engineer",
                "Requires strong expertise in Docker, Kubernetes, CI/CD pipelines (GitHub Actions, GitLab CI), infrastructure as code (Terraform), and cloud platforms like AWS or Azure."
            ]
        ],
        inputs=[job_title_input, job_req_input]
    )

if __name__ == "__main__":
    demo.launch()
