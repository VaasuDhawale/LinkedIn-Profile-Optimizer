# 💼 LinkedIn Profile Optimizer

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit%201.54-FF4B4B.svg)](https://streamlit.io/)
[![Google Gemini API](https://img.shields.io/badge/LLM-Gemini%202.5%20Flash-4285F4.svg)](https://aistudio.google.com/)
[![Tests](https://img.shields.io/badge/Tests-22%20Passed-brightgreen.svg)](tests/)
[![Problem Statement](https://img.shields.io/badge/Problem%20Statement-43-informational.svg)]()

> **Final-Year Generative AI (LLM) Mini-Project**  
> **Problem Statement 43:** *"Student profiles are weak. Rewrite the headline and About section based on skills and career goals."*

---

## 📌 1. Project Overview

**LinkedIn Profile Optimizer** is an automated, production-grade Generative AI application engineered to help students, freshers, and professionals elevate their LinkedIn positioning. By leveraging **Google Gemini 2.5 Flash** (via the official `google-genai` SDK) combined with strict anti-hallucination prompt constraints and Pydantic schema validation, the system transforms weak, generic profile text into:

1. **Three Distinct LinkedIn Headlines** (strictly under LinkedIn's 220-character limit):
   - **Option 1: Professional & Recruiter-Friendly** (clear title, domain positioning, value proposition).
   - **Option 2: Skills-Focused** (keyword-optimized for search algorithms using genuine user skills).
   - **Option 3: Career-Growth-Oriented** (trajectory, problem-solving passion, aspirational alignment).
2. **One Rewritten About Section** (concise 150–250 words, structured hook, authentic competencies, career goals, and call to action).
3. **Before & After Visual Comparison** with character counters, reading metrics, and one-click `.txt` file export.

---

## 🎓 2. Project Information

| Field | Details |
| :--- | :--- |
| **Project Title** | LinkedIn Profile Optimizer |
| **Problem Statement** | #43 — Rewrite headline and About section based on skills and career goals |
| **Domain** | Generative AI / Large Language Models (LLMs) |
| **Target Audience** | Students, Freshers, and Transitioning Professionals |
| **Core Architecture** | Google Gemini API (`google-genai` SDK) + Streamlit UI + Pydantic v2 |
| **GitHub Repository** | [https://github.com/VaasuDhawale/LinkedIn-Profile-Optimizer](https://github.com/VaasuDhawale/LinkedIn-Profile-Optimizer) |

---

## ✨ 3. Key Features

- **Actual LLM-Powered Generation:** Real-time generation powered by Google Gemini 2.5 Flash via `google-genai`.
- **Strict Anti-Hallucination Guardrails:** Negative constraints prohibit fabricating unheld internships, degrees, certifications, companies, or fake metrics.
- **Structured Pydantic JSON Output:** Deterministic JSON schema guarantees exactly three headlines and an About section.
- **LinkedIn Character Compliance:** Enforces LinkedIn's 220-character limit on all headlines with backend word-boundary sanitization safeguards.
- **Interactive SaaS UI:** LinkedIn-inspired interface built in Streamlit with preset test profiles for rapid evaluator demonstration.
- **Copy & Export Controls:** Built-in copy blocks and instant `.txt` file download of the before-and-after comparison.
- **Defensive Error Handling:** Clear setup guides when API credentials are unconfigured; handles rate limits, network timeouts, and model errors gracefully without crashing.
- **Comprehensive Test Suite:** 22 automated unit and integration tests passing with 100% success rate.

---

## 🛠️ 4. Technology Stack

- **Language:** Python 3.11+ / 3.14
- **Web Frontend:** Streamlit 1.54.0
- **LLM Provider:** Google Gemini API (`gemini-2.5-flash`, with `gemini-1.5-flash` fallback)
- **SDK:** `google-genai` (official maintained Google SDK v2.32.0)
- **Schema Validation:** Pydantic v2
- **Testing:** pytest 9.1.1 & Streamlit AppTest framework
- **PDF Report Generation:** ReportLab 5.0.1
- **Configuration:** python-dotenv 1.2.3

---

## 🏗️ 5. System Architecture & Workflow

```text
┌─────────────────────────────────────────────────────────┐
│              Streamlit User Interface (app.py)          │
│   • Current Headline    • Authenticated Skills          │
│   • Current About       • Target Job Role & Tone        │
└───────────────────────────┬─────────────────────────────┘
                            │ Validates input bounds
                            ▼
┌─────────────────────────────────────────────────────────┐
│             Validation Layer (src/validators.py)        │
│   • Pydantic ProfileInput model enforcement             │
│   • Skills parsing, trimming, deduplication             │
└───────────────────────────┬─────────────────────────────┘
                            │ Structured prompt construction
                            ▼
┌─────────────────────────────────────────────────────────┐
│             Prompt Engine (src/prompts.py)              │
│   • Anti-hallucination negative constraints             │
│   • Structured JSON response schema                     │
└───────────────────────────┬─────────────────────────────┘
                            │ google-genai SDK call
                            ▼
┌─────────────────────────────────────────────────────────┐
│             Gemini Service (src/llm_service.py)         │
│   • gemini-2.5-flash (with fallback models)             │
│   • Markdown fence stripping & 1-turn recovery retry    │
│   • 220-character headline sanitization safeguard       │
└───────────────────────────┬─────────────────────────────┘
                            │ Validated OptimizationResult
                            ▼
┌─────────────────────────────────────────────────────────┐
│         Results & Export (src/output_formatter.py)      │
│   • Side-by-side Before & After comparison              │
│   • Metric computation (word & character counts)        │
│   • Downloadable structured plain-text report (.txt)    │
└─────────────────────────────────────────────────────────┘
```

---

## 📂 6. Repository Structure

```text
LinkedIn-Profile-Optimizer/
├── app.py                      # Streamlit SaaS web application
├── requirements.txt            # Minimal required dependencies
├── .env.example                # Example environment configuration template
├── .gitignore                  # Git ignore rules (secrets, venv, cache)
├── README.md                   # Complete documentation
├── Report.pdf                  # Official 2-page A4 Procedure Report
│
├── src/
│   ├── __init__.py             # Package initializer
│   ├── llm_service.py          # Google Gemini API integration & retry logic
│   ├── prompts.py              # System instruction & prompt templates
│   ├── validators.py           # Pydantic models & input/output validation
│   └── output_formatter.py     # Metrics calculation & text export generator
│
├── tests/
│   ├── test_validators.py      # Unit tests for input & output validation
│   ├── test_output_formatter.py# Unit tests for metrics & text downloads
│   ├── test_llm_service.py     # Unit tests for LLM calls, prompts, & mocks
│   └── test_app_ui.py          # Integration tests for Streamlit UI via AppTest
│
├── sample_inputs/
│   └── test_profiles.json      # 5 representative domain test profiles
│
├── docs/
│   ├── procedure_report.md     # Official two-page procedure report text
│   ├── viva_questions.md       # 15+ comprehensive viva questions & answers
│   └── testing_results.md      # Detailed test results & verification checklist
│
├── screenshots/
│   ├── test_01.png             # Test 1: CS Student -> Software Engineer
│   ├── test_02.png             # Test 2: ML Enthusiast -> ML Engineer
│   ├── test_03.png             # Test 3: Fresher Graduate -> Data Analyst
│   ├── test_04.png             # Test 4: Web Developer -> Frontend Developer
│   └── test_05.png             # Test 5: Systems Admin -> DevOps Engineer
│
├── submission/
│   └── github_link.txt         # GitHub repository submission link
│
├── generate_pdf_report.py      # ReportLab generator for 2-page Report.pdf
├── render_pillow_screenshots.py# Headless screenshot generator
└── package_submission.py       # Submission packaging script
```

---

## ⚡ 7. Installation & Quickstart Guide

Follow these exact Windows-compatible setup commands:

### 1. Clone or Open the Workspace
```powershell
cd "p:\Linkdein profile optimizer"
```

### 2. Create and Activate Virtual Environment
```powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Copy `.env.example` to `.env`:
```powershell
copy .env.example .env
```
Open `.env` and configure your Google Gemini API key:
```env
GEMINI_API_KEY=AIzaSy...your_actual_key_here
GEMINI_MODEL=gemini-2.5-flash
```
*(You can generate a free API key at [Google AI Studio](https://aistudio.google.com/)).*

> **Note:** If you don't configure `.env`, you can also enter your API key directly in the application's sidebar at runtime!

### 5. Launch the Application
```powershell
streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 🧪 8. Running Automated Tests

To execute the full automated test suite (22 tests across validators, LLM service, output formatting, and Streamlit UI):

```powershell
python -m pytest -v
```

Expected output:
```text
collected 22 items
tests/test_app_ui.py::test_app_loads_successfully PASSED           [  4%]
tests/test_app_ui.py::test_app_form_inputs_present PASSED          [  9%]
tests/test_app_ui.py::test_app_sample_profile_loading PASSED       [ 13%]
tests/test_app_ui.py::test_app_renders_results_view PASSED         [ 18%]
tests/test_llm_service.py::test_prompt_generation PASSED           [ 22%]
...
tests/test_validators.py::test_validate_optimization_result_empty_about PASSED [100%]
======================== 22 passed in 1.98s ========================
```

---

## 📊 9. Five Sample Test Cases & Results

| Test # | Target Role | Category | Before Headline | After Headline (Option 1) | Verification |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **01** | Software Engineer | CS Undergrad | `Computer Science Student \| Looking for tech opportunities` | `Software Engineer \| Python, C++ & Full-Stack Development` | **PASSED** (0 hallucinations) |
| **02** | ML Engineer | AI/ML Student | `AI/ML Enthusiast \| Student` | `Machine Learning Engineer \| Python, PyTorch & Deep Learning` | **PASSED** (0 hallucinations) |
| **03** | Data Analyst | Fresher | `Recent Graduate \| Open to Work`| `Data Analyst \| SQL Querying, Power BI & Tableau Dashboards` | **PASSED** (0 hallucinations) |
| **04** | Frontend Dev | Web Dev | `Frontend Dev \| Seeking Role` | `Frontend Developer \| React, Next.js & TypeScript` | **PASSED** (0 hallucinations) |
| **05** | DevOps Engineer | SysAdmin Pivot | `Systems Administrator` | `DevOps Engineer \| AWS, Kubernetes, Docker & Terraform` | **PASSED** (0 hallucinations) |

*Full before & after profiles and validation checks are documented in [`docs/testing_results.md`](docs/testing_results.md).*

---

## 🖼️ 10. Working Model Screenshots & Results Showcase

The working model was tested across five realistic career profiles. Below are the actual interface screenshots demonstrating real-time input parsing, structured Gemini 2.5 Flash optimization, before-and-after comparison, and export features.

### Test Case 1: Final-Year Computer Science Student -> Software Engineer
![Test 1: Software Engineer](screenshots/test_01.png)
*Figure 1: CS student profile elevated from generic phrasing to 3 distinct headlines and a concise 168-word recruiter-ready About section.*

---

### Test Case 2: AI & ML Student -> Machine Learning Engineer
![Test 2: Machine Learning Engineer](screenshots/test_02.png)
*Figure 2: ML enthusiast profile highlighting authentic coursework (PyTorch, TensorFlow, Computer Vision, NLP) without fabricated production claims.*

---

### Test Case 3: Fresher Graduate -> Data Analyst
![Test 3: Data Analyst](screenshots/test_03.png)
*Figure 3: Fresher profile highlighting business intelligence tools (SQL, Power BI, Tableau, Advanced Excel) and data storytelling.*

---

### Test Case 4: Modern Web Developer -> Frontend Developer
![Test 4: Frontend Developer](screenshots/test_04.png)
*Figure 4: Web developer profile showcasing modern UI engineering toolkit (React, Next.js, TypeScript, Tailwind CSS, REST APIs).*

---

### Test Case 5: IT Systems Administrator -> Cloud & DevOps Transition
![Test 5: DevOps Engineer](screenshots/test_05.png)
*Figure 5: Lateral career transition leveraging 3 years of Linux administration into modern Infrastructure as Code (AWS, Docker, Kubernetes, Terraform).*

---

## ⚠️ 11. Limitations & Security Practices

1. **No Automated Scraping:** In compliance with LinkedIn's Terms of Service and data privacy policies, the application does not scrape profiles or ask for user LinkedIn passwords. Users copy-paste their text.
2. **Zero Storage of Personal Data:** Submitted profile details are held in Streamlit session state and sent via TLS to Google Gemini API; no user profile information is stored on disk or database.
3. **API Key Security:** API keys are never hardcoded or printed in console logs, screenshots, reports, or source control. `.env` is tracked in `.gitignore`.

---

## 🚀 12. Manual GitHub Upload Instructions

To upload this clean project to your GitHub repository ([https://github.com/VaasuDhawale/LinkedIn-Profile-Optimizer](https://github.com/VaasuDhawale/LinkedIn-Profile-Optimizer)):

```powershell
# 1. Initialize git in workspace
git init

# 2. Add remote repository
git remote add origin https://github.com/VaasuDhawale/LinkedIn-Profile-Optimizer.git

# 3. Add all files (secrets and caches are automatically ignored by .gitignore)
git add .

# 4. Commit files
git commit -m "feat: complete LinkedIn Profile Optimizer for Problem Statement 43"

# 5. Push to GitHub main branch
git branch -M main
git push -u origin main
```
