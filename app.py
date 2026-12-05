"""LinkedIn Profile Optimizer | Problem Statement 43.

Streamlit frontend. Retains the existing src validators, Gemini service and
export formatter; no additional runtime dependencies are required.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from typing import Any

import streamlit as st
from dotenv import load_dotenv

from src.validators import (
    HeadlineItem, OptimizationResult, ProfileInput, parse_skills,
    validate_optimization_result, validate_profile_input,
)
from src.llm_service import GeminiOptimizerService, MissingAPIKeyError, LLMServiceError
from src.output_formatter import compute_profile_metrics, generate_download_text

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")

APP_NAME = "LinkedIn Profile Optimizer"
REPO_URL = "https://github.com/VaasuDhawale/LinkedIn-Profile-Optimizer"
DEFAULT_MODEL = "gemini-2.5-flash"
LEVELS = ("Student", "Fresher", "Experienced Professional")
TONES = ("Professional", "Confident", "Concise")
HEADLINE_LIMIT = 220
ABOUT_LIMIT = 2600  # UI publishing target; backend accepts longer draft input.
ABOUT_WORD_TARGET = (150, 250)
FIELDS = {
    "headline_input": "", "about_input": "", "skills_input": "",
    "role_input": "", "level_input": "Student", "goal_input": "",
    "tone_input": "Professional",
}

CSS = """
<style>
.block-container {max-width: 1320px; padding-top: 2.2rem; padding-bottom: 2rem;}
[data-testid="stSidebar"] .stCaption {line-height: 1.5;}
.lp-hero {
  position: relative; overflow: hidden; border-radius: 22px;
  padding: clamp(24px, 4vw, 48px); margin-bottom: 1.7rem;
  background: radial-gradient(ellipse at 95% 0%, #377eda 0%, transparent 50%),
              linear-gradient(135deg, #071d38, #0a417b 70%, #0a66c2);
  color: #fff; box-shadow: 0 14px 34px rgba(10,65,130,.19);
  border: 1px solid #427cba;
}
.lp-hero h1 {color:#fff!important; font-size:clamp(1.8rem,4vw,3rem);
  letter-spacing:-.045em; line-height:1.12; margin:.7rem 0; padding:0;}
.lp-hero p {color:#dbeafe!important; max-width:780px; font-size:1.02rem;
  line-height:1.65; margin:0;}
.lp-eyebrow {display:inline-block; font-size:.72rem; font-weight:700;
  letter-spacing:.12em; color:#e0f2fe; border:1px solid #77a6d6;
  border-radius:999px; padding:6px 12px; background:#ffffff12;}
.lp-section {font-size:.72rem; font-weight:750; text-transform:uppercase;
  letter-spacing:.13em; color:inherit; opacity:.75; margin:.7rem 0 .3rem;}
.lp-chip {display:inline-block; padding:5px 10px; margin:3px 4px 3px 0;
  border:1px solid #7b9abd80; border-radius:999px; background:#0a66c212;
  font-size:.82rem; overflow-wrap:anywhere; max-width:100%;}
.lp-result {padding:15px 18px; border-radius:12px; border:1px solid #7895b450;
  border-left:4px solid #2781dd; background:#0a66c209; margin:.4rem 0 .7rem;
  overflow-wrap:anywhere; line-height:1.65; white-space:pre-wrap;}
.lp-result.lp-about {border-left-color:#24a68a;}
[data-testid="stMetric"] {border:1px solid #7895b440; border-radius:14px;
  padding:15px 17px; background:#7895b409; min-width:0;}
[data-testid="stMetricValue"] {font-size:clamp(1.3rem,2.5vw,2rem);}
.stButton button, .stDownloadButton button {border-radius:10px; min-height:42px;
  font-weight:600; transition:box-shadow .15s ease;}
.stButton button:hover, .stDownloadButton button:hover {box-shadow:0 3px 12px #0a66c220;}
.lp-footer {border-top:1px solid #7895b440; padding-top:1.3rem;
  margin-top:2.5rem; text-align:center; font-size:.82rem; opacity:.8;}
@media(max-width:640px) {.block-container{padding:1.2rem 1rem;}.lp-hero{border-radius:16px;}}
@media(prefers-reduced-motion:reduce) {.stButton button,.stDownloadButton button{transition:none;}}
</style>
"""


@dataclass(frozen=True)
class Run:
    profile: ProfileInput
    result: OptimizationResult
    source: str
    requested_model: str | None
    created_at: str


def init_state() -> None:
    for key, value in FIELDS.items():
        st.session_state.setdefault(key, value)
    st.session_state.setdefault("run", None)
    st.session_state.setdefault("consent", False)
    st.session_state.setdefault("sample_notice", "")
    st.session_state.setdefault("query_sample_processed", False)
    st.session_state.setdefault("api_key_input", "")
    st.session_state.setdefault("model_input", os.getenv("GEMINI_MODEL", DEFAULT_MODEL).strip() or DEFAULT_MODEL)


def reset_workspace() -> None:
    """Callback executes before widgets are instantiated on the next rerun."""
    st.session_state.update(FIELDS)
    st.session_state.update(run=None, consent=False, sample_notice="", sample_picker="")
    st.session_state["query_sample_processed"] = True
    if "test" in st.query_params:
        del st.query_params["test"]


def make_run(profile: ProfileInput, result: OptimizationResult, source: str,
             model: str | None = None) -> Run:
    return Run(profile, result, source, model, datetime.now(timezone.utc).isoformat())


def profile_payload() -> tuple[bool, list[str], ProfileInput | None]:
    return validate_profile_input(
        headline=st.session_state["headline_input"],
        about=st.session_state["about_input"],
        skills_raw=st.session_state["skills_input"],
        target_role=st.session_state["role_input"],
        experience_level=st.session_state["level_input"],
        career_goal=st.session_state["goal_input"],
        tone=st.session_state["tone_input"],
    )


def load_samples() -> tuple[list[dict[str, Any]], str | None]:
    try:
        data = json.loads((ROOT / "sample_inputs" / "test_profiles.json").read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise ValueError("Expected a list")
        samples = []
        seen = set()
        for item in data:
            required = ("id", "name", "headline", "about", "skills", "target_role")
            if not isinstance(item, dict) or not all(isinstance(item.get(k), str) for k in required):
                continue
            if not item["id"] or item["id"] in seen:
                continue
            seen.add(item["id"])
            samples.append(item)
        return samples, None
    except FileNotFoundError:
        return [], "Sample profiles are not installed. You can enter your own profile."
    except (OSError, UnicodeError, ValueError):
        return [], "Sample profiles could not be read. Manual input remains available."


def validate_output(result: OptimizationResult) -> list[str]:
    valid, errors = validate_optimization_result(result)
    issues = list(errors) if not valid else []
    normalized = {" ".join(h.text.casefold().split()) for h in result.headlines}
    if len(normalized) != len(result.headlines):
        issues.append("Headline alternatives must be distinct.")
    if len(result.optimized_about.strip()) > ABOUT_LIMIT:
        issues.append(f"About section exceeds the {ABOUT_LIMIT}-character publishing target.")
    return issues


def apply_sample(sample: dict[str, Any], show_demo: bool = False) -> None:
    level = sample.get("experience_level", "Student")
    tone = sample.get("tone", "Professional")
    goal = sample.get("career_goal", "")
    st.session_state.update({
        "headline_input": sample["headline"][:300],
        "about_input": sample["about"][:4000],
        "skills_input": sample["skills"][:4000],
        "role_input": sample["target_role"][:100],
        "level_input": level if level in LEVELS else LEVELS[0],
        "goal_input": goal[:500] if isinstance(goal, str) else "",
        "tone_input": tone if tone in TONES else TONES[0],
        "run": None, "consent": False,
        "sample_notice": f"Loaded sample: {sample['name']}",
    })
    if not show_demo:
        return
    try:
        valid, _, profile = profile_payload()
        if not valid or profile is None:
            raise ValueError("Invalid sample profile")
        result = OptimizationResult(
            headlines=[HeadlineItem.model_validate(h) for h in sample["optimized_headlines"]],
            optimized_about=sample["optimized_about"],
        )
        if validate_output(result):
            raise ValueError("Invalid saved output")
        st.session_state["run"] = make_run(profile, result, "Saved demonstration")
    except (KeyError, TypeError, ValueError):
        st.session_state["sample_notice"] += " — saved output unavailable; inputs are ready."


def process_sample_link(samples: list[dict[str, Any]]) -> None:
    if st.session_state["query_sample_processed"]:
        return
    st.session_state["query_sample_processed"] = True
    test_id = st.query_params.get("test")
    if test_id:
        sample = next((item for item in samples if item["id"] == test_id), None)
        if sample:
            apply_sample(sample, show_demo=True)
        else:
            st.session_state["sample_notice"] = "Unknown sample link. Enter your own details below."


def render_header() -> None:
    st.markdown("""
    <div class="lp-hero">
      <span class="lp-eyebrow">CAREER INTELLIGENCE &nbsp; / &nbsp; GEN AI</span>
      <h1>Build a profile that opens doors.</h1>
      <p>Turn your genuine skills and career goals into three targeted LinkedIn
      headlines and a polished About section. Compare the results, review the
      evidence, and export the version that best represents you.</p>
    </div>""", unsafe_allow_html=True)


def section(label: str) -> None:
    st.markdown(f'<div class="lp-section">{escape(label)}</div>', unsafe_allow_html=True)


def skill_chips(skills: list[str]) -> None:
    if skills:
        chips = "".join(f'<span class="lp-chip">{escape(skill)}</span>' for skill in skills)
        st.markdown(f'<div>{chips}</div>', unsafe_allow_html=True)


def result_card(text: str, about: bool = False) -> None:
    css_class = "lp-result lp-about" if about else "lp-result"
    st.markdown(f'<div class="{css_class}">{escape(text)}</div>', unsafe_allow_html=True)


def render_sidebar() -> tuple[GeminiOptimizerService, str]:
    with st.sidebar:
        st.title("Profile Optimizer")
        st.caption("AI career workspace · PS 43")
        st.divider()
        st.subheader("AI configuration")
        st.text_input("Your Gemini API key (optional override)", key="api_key_input", type="password",
                      help="Use your own key or a locally configured GEMINI_API_KEY. Never commit keys to Git.")
        st.text_input("Gemini model ID", key="model_input", max_chars=120,
                      help="Enter a model available to your Google AI Studio account.")
        model = st.session_state["model_input"].strip() or DEFAULT_MODEL
        service = GeminiOptimizerService(api_key=st.session_state["api_key_input"].strip(), model_name=model)
        if service.is_configured():
            st.success("API key configured")
            st.caption("Presence check only. Live requests verify credentials and access.")
        else:
            st.warning("Live AI is not configured")
        st.markdown("[Get an API key](https://aistudio.google.com/)")
        st.caption("The backend may try a fallback model if the requested model fails.")
        st.divider()
        st.subheader("Workspace")
        st.button("Clear profile and results", on_click=reset_workspace, use_container_width=True)
        st.caption("Clearing the workspace retains API settings for this session.")
        st.divider()
        st.subheader("Project information")
        st.caption("Problem Statement 43 · Generative AI / LLMs · Streamlit + Pydantic")
        st.markdown(f"[View source on GitHub]({REPO_URL})")
        st.markdown("[Google Gemini API terms](https://ai.google.dev/gemini-api/terms)")
    return service, model


def render_sample_picker(samples: list[dict[str, Any]], warning: str | None) -> None:
    if warning:
        st.caption(warning)
    if samples:
        by_id = {s["id"]: s for s in samples}
        with st.expander("Explore evaluation presets", expanded=False):
            chosen = st.selectbox("Sample profile", ["", *by_id], key="sample_picker",
                                  format_func=lambda value: by_id[value]["name"] if value else "Choose a sample")
            a, b = st.columns(2)
            with a:
                load = st.button("Load sample inputs", disabled=not chosen, use_container_width=True)
            with b:
                demo = st.button("View saved demonstration", disabled=not chosen, use_container_width=True)
            if chosen and (load or demo):
                apply_sample(by_id[chosen], show_demo=demo)
                if "test" in st.query_params:
                    del st.query_params["test"]
    if st.session_state["sample_notice"]:
        st.text(st.session_state["sample_notice"])


def render_inputs() -> bool:
    section("01 / Profile workspace")
    st.subheader("Tell us about your profile")
    st.caption("Use only skills and experience you can substantiate. Fields marked * are required.")
    left, right = st.columns([1, 1.15], gap="large")
    with left:
        st.text_input("Current headline *", key="headline_input", max_chars=300,
                      placeholder="Final-year Computer Science student")
        st.caption(f"{len(st.session_state['headline_input'])}/300 input characters")
        st.text_area("Your genuine skills *", key="skills_input", height=100, max_chars=4000,
                     placeholder="Python, SQL, Git, Machine Learning",
                     help="Separate skills using commas, semicolons or new lines.")
        skills = parse_skills(st.session_state["skills_input"])
        skill_chips(skills)
        if skills:
            st.caption(f"{len(skills)} unique skills accepted by the validator")
        st.text_input("Target role *", key="role_input", max_chars=100, placeholder="AI Engineer")
    with right:
        st.text_area("Current About section *", key="about_input", height=280, max_chars=4000,
                     placeholder="Describe your education, projects, experience and interests...")
        about = st.session_state["about_input"]
        st.caption(f"{len(about.split())} words · {len(about)}/4000 input characters")
    with st.expander("Career preferences", expanded=True):
        a, b = st.columns(2)
        with a:
            st.selectbox("Experience level", LEVELS, key="level_input")
        with b:
            st.selectbox("Writing tone", TONES, key="tone_input")
        st.text_input("Career aspiration", key="goal_input", max_chars=500,
                      placeholder="Build reliable AI systems and grow as a software engineer")
    st.checkbox("I agree to send these profile details to Google Gemini for live optimization.", key="consent")
    st.caption("Avoid phone numbers, addresses, passwords and other private information. Google processes live requests under its applicable terms.")
    return st.button("Optimize my profile", type="primary", use_container_width=True)


def optimize(service: GeminiOptimizerService, requested_model: str) -> None:
    valid, errors, profile = profile_payload()
    if not valid or profile is None:
        for error in errors:
            st.error(error)
        return
    if not st.session_state["consent"]:
        st.warning("Consent is required before sending your profile to Gemini.")
        return
    if not service.is_configured():
        st.error("Configure a Gemini API key in the sidebar before generating live results.")
        return
    with st.spinner("Analyzing your profile and generating three headline alternatives..."):
        try:
            result = service.optimize_profile(profile)
            issues = validate_output(result)
            if issues:
                st.error("The generated result did not pass publishing checks. Try again or choose another model.")
                for issue in issues:
                    st.text(issue)
                return
            # Commit profile and result together, only after successful validation.
            st.session_state["run"] = make_run(profile, result, "Live Gemini request", requested_model)
            st.success("Optimization complete. Review the generated content before publishing.")
        except MissingAPIKeyError:
            st.error("Gemini rejected the API credentials. Check your key and permissions.")
        except LLMServiceError as exc:
            message = str(exc).casefold()
            if any(token in message for token in ("429", "quota", "rate limit", "resource_exhausted")):
                st.error("Gemini quota or rate limit reached. Check your provider limits before retrying.")
            else:
                st.error("Gemini could not complete the request. Check model access, connectivity and configuration.")
        except Exception:
            # Do not display raw SDK exceptions, which may contain sensitive details.
            st.error("An unexpected error occurred. Verify the project setup and try again.")


def contains_term(text: str, term: str) -> bool:
    """Literal, case-insensitive boundary match; supports C++, C#, .NET, etc."""
    term = term.strip()
    if not term:
        return False
    return bool(re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, flags=re.IGNORECASE))


def coverage(text: str, skills: list[str]) -> tuple[list[str], list[str]]:
    present = [skill for skill in skills if contains_term(text, skill)]
    missing = [skill for skill in skills if skill not in present]
    return present, missing


def quality_checks(headline: str, about: str, profile: ProfileInput) -> dict[str, bool]:
    words = len(about.split())
    matches, _ = coverage(headline + "\n" + about, profile.skills)
    return {
        "Headline is within 220 characters": 5 <= len(headline.strip()) <= HEADLINE_LIMIT,
        "Target role appears literally": contains_term(headline + "\n" + about, profile.target_role),
        "At least half of supplied skills are mentioned": len(matches) * 2 >= len(profile.skills) and bool(profile.skills),
        "About is within the character target": 50 <= len(about.strip()) <= ABOUT_LIMIT,
        "About is within the 150–250 word target": ABOUT_WORD_TARGET[0] <= words <= ABOUT_WORD_TARGET[1],
    }


def render_analytics(run: Run, selected: int) -> None:
    profile, result = run.profile, run.result
    headline = result.headlines[selected].text
    before = quality_checks(profile.headline, profile.about, profile)
    after = quality_checks(headline, result.optimized_about, profile)
    metrics = compute_profile_metrics(profile, result)
    present, missing = coverage(headline + "\n" + result.optimized_about, profile.skills)
    old_present, _ = coverage(profile.headline + "\n" + profile.about, profile.skills)
    percent = round(100 * len(present) / max(1, len(profile.skills)))
    old_percent = round(100 * len(old_present) / max(1, len(profile.skills)))
    columns = st.columns(4)
    columns[0].metric("Publishing checks", f"{sum(after.values())}/{len(after)}", f"{sum(after.values())-sum(before.values()):+d} checks")
    columns[1].metric("Skill coverage", f"{percent}%", f"{percent-old_percent:+d} pp")
    columns[2].metric("About words", metrics["optimized"]["about_words"], metrics["optimized"]["word_count_diff"], delta_color="off")
    columns[3].metric("Selected headline", f"{len(headline)}/{HEADLINE_LIMIT}")
    st.caption("These are transparent text-based checks, not LinkedIn rankings, recruiter ratings or ATS predictions. Literal matching may miss synonyms and cannot verify experience.")
    st.table({"Publishing check": list(before), "Original": ["Pass" if v else "Review" for v in before.values()],
              "Optimized": ["Pass" if v else "Review" for v in after.values()]})
    st.markdown("**Supplied skills mentioned in the selected headline or About**")
    st.progress(percent / 100)
    skill_chips(present)
    if missing:
        st.caption("Skills not literally mentioned (not necessarily a problem):")
        skill_chips(missing)


def export_filename(role: str) -> str:
    safe = re.sub(r"[^\w-]+", "_", role.casefold(), flags=re.UNICODE).strip("_")[:60]
    return "linkedin_profile_" + (safe or "optimized")


def render_exports(run: Run, selected: int) -> None:
    profile, result = run.profile, run.result
    headline = result.headlines[selected].text
    metadata = {"source": run.source, "requested_model": run.requested_model,
                "created_at_utc": run.created_at, "selected_headline": headline}
    txt = (f"Source: {run.source}\nRequested model: {run.requested_model or 'Not applicable'}\n"
           f"Selected headline: {headline}\n\n" + generate_download_text(profile, result))
    json_data = json.dumps({"metadata": metadata, "original": profile.model_dump(mode="json"),
                            "optimized": result.model_dump(mode="json")}, indent=2, ensure_ascii=False)
    # Plain text values are kept inside a dynamically sized Markdown code fence.
    content = f"{headline}\n\n{result.optimized_about}"
    longest = max((len(x) for x in re.findall(r"`+", content)), default=0)
    fence = "`" * max(3, longest + 1)
    markdown = f"# LinkedIn profile\n\nSource: {run.source}\n\n## Selected headline and About\n\n{fence}text\n{content}\n{fence}\n"
    stem = export_filename(profile.target_role)
    st.caption("TXT and JSON include your original profile. Markdown contains the selected headline and About only. Keep downloaded files private if needed.")
    a, b, c = st.columns(3)
    a.download_button("Download TXT", txt, file_name=f"{stem}.txt", mime="text/plain", use_container_width=True)
    b.download_button("Download JSON", json_data, file_name=f"{stem}.json", mime="application/json", use_container_width=True)
    c.download_button("Download Markdown", markdown, file_name=f"{stem}.md", mime="text/markdown", use_container_width=True)


def render_results(run: Run) -> None:
    st.divider()
    section("02 / Optimization results")
    st.subheader("Your optimized profile")
    if run.source == "Saved demonstration":
        st.info("Saved evaluation example — no live Gemini request was made for this result.")
    else:
        st.caption(f"Live Gemini request · Requested model: {run.requested_model} · Actual fallback model not reported by the service.")
    valid, _, current = profile_payload()
    if not valid or current is None or current != run.profile:
        st.warning("Your inputs have changed. The results below belong to the previous profile. Generate again to update them.")
    st.text(f"Target role: {run.profile.target_role}")
    selected = st.radio("Select a headline for analysis and export", options=list(range(len(run.result.headlines))),
                        format_func=lambda i: f"Option {i+1} — {run.result.headlines[i].style}",
                        horizontal=True, key=f"selected_headline_{run.created_at}")
    tab1, tab2, tab3 = st.tabs(["Profile comparison", "Quality analytics", "Export profile"])
    with tab1:
        before, after = st.columns(2, gap="large")
        with before:
            st.subheader("Original profile")
            st.markdown("**Current headline**")
            result_card(run.profile.headline)
            st.markdown("**Current About**")
            result_card(run.profile.about, about=True)
            st.markdown("**Supplied skills**")
            skill_chips(run.profile.skills)
        with after:
            st.subheader("Optimized profile")
            for i, h in enumerate(run.result.headlines):
                st.markdown(f"**Option {i+1}**" + (" · Selected" if i == selected else ""))
                st.text(h.style)
                result_card(h.text)
                st.caption(f"{len(h.text)}/{HEADLINE_LIMIT} characters")
                with st.expander(f"Copy headline {i+1}"):
                    st.code(h.text, language=None)
            st.markdown("**Rewritten About section**")
            result_card(run.result.optimized_about, about=True)
            st.caption(f"{len(run.result.optimized_about.split())} words · {len(run.result.optimized_about)}/{ABOUT_LIMIT} characters")
            with st.expander("Copy About section"):
                st.code(run.result.optimized_about, language=None)
    with tab2:
        render_analytics(run, selected)
    with tab3:
        render_exports(run, selected)
    st.info("Before publishing, verify every skill, achievement and experience claim. AI-generated text is not independently fact-checked.")


def main() -> None:
    st.set_page_config(page_title=f"{APP_NAME} | PS 43", page_icon="💼", layout="wide", initial_sidebar_state="expanded")
    st.markdown(CSS, unsafe_allow_html=True)
    init_state()
    samples, warning = load_samples()
    process_sample_link(samples)
    service, model = render_sidebar()
    render_header()
    render_sample_picker(samples, warning)
    if render_inputs():
        optimize(service, model)
    run = st.session_state["run"]
    if run is not None:
        render_results(run)
    else:
        st.divider()
        st.caption("Your headline alternatives, About section and quality checks will appear here after a successful optimization or saved demonstration.")
    st.markdown("""<div class="lp-footer"><strong>LinkedIn Profile Optimizer</strong> · PS 43 · Generative AI mini-project<br>
    Independent educational project, not affiliated with LinkedIn. This frontend uses session state rather than a profile database.</div>""", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
