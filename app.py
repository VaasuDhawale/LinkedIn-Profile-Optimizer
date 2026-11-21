"""
app.py - Streamlit Frontend for LinkedIn Profile Optimizer (Problem Statement 43).
Student: Pranav Dhawale (Roll No: 43) | LY AIA-7 | MIT ADT University, Pune.
"""

import os
import json
import streamlit as st
from dotenv import load_dotenv

from src.validators import (
    validate_profile_input,
    parse_skills,
    ProfileInput,
    OptimizationResult,
)
from src.llm_service import (
    GeminiOptimizerService,
    MissingAPIKeyError,
    LLMServiceError,
)
from src.output_formatter import (
    compute_profile_metrics,
    generate_download_text,
)

# Load environment configuration
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="LinkedIn Profile Optimizer | PS 43",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for LinkedIn-inspired SaaS UI
st.markdown("""
<style>
    /* Primary font & colors */
    :root {
        --linkedin-blue: #0A66C2;
        --linkedin-dark-blue: #004182;
        --linkedin-light-blue: #E8F3FC;
        --card-bg: #FFFFFF;
        --border-color: #E0E0E0;
    }
    
    /* Main container tweaks */
    .main-header {
        background: linear-gradient(135deg, #0A66C2 0%, #004182 100%);
        padding: 24px 30px;
        border-radius: 12px;
        color: white;
        margin-bottom: 25px;
        box-shadow: 0 4px 12px rgba(10, 102, 194, 0.15);
    }
    .main-header h1 {
        color: white !important;
        font-size: 2.1rem;
        font-weight: 700;
        margin-bottom: 6px;
    }
    .main-header p {
        color: #E8F3FC !important;
        font-size: 1.05rem;
        margin-bottom: 0;
    }
    
    /* Cards and containers */
    .saas-card {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 18px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
    }
    .saas-card-header {
        font-weight: 600;
        font-size: 1.1rem;
        color: #111827;
        margin-bottom: 12px;
        border-bottom: 1px solid #F3F4F6;
        padding-bottom: 8px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }
    
    /* Headline cards */
    .headline-card {
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-left: 5px solid #0A66C2;
        border-radius: 8px;
        padding: 14px 18px;
        margin-bottom: 14px;
        transition: transform 0.15s ease-in-out;
    }
    .headline-card:hover {
        background: #F1F5F9;
    }
    .headline-tag {
        display: inline-block;
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: #0A66C2;
        background: #E8F3FC;
        padding: 3px 8px;
        border-radius: 4px;
        margin-bottom: 6px;
    }
    .headline-body {
        font-size: 1.02rem;
        font-weight: 500;
        color: #1E293B;
        line-height: 1.45;
    }
    .headline-meta {
        font-size: 0.8rem;
        color: #64748B;
        margin-top: 6px;
    }

    /* About content card */
    .about-card {
        background: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-left: 5px solid #10B981;
        border-radius: 8px;
        padding: 16px 20px;
        font-size: 0.98rem;
        line-height: 1.65;
        color: #1E293B;
        white-space: pre-wrap;
    }

    /* Skill badges */
    .skill-chip {
        display: inline-block;
        background-color: #E2E8F0;
        color: #334155;
        font-size: 0.82rem;
        font-weight: 500;
        padding: 4px 10px;
        border-radius: 14px;
        margin-right: 6px;
        margin-bottom: 6px;
    }

    /* Footer */
    .app-footer {
        text-align: center;
        margin-top: 45px;
        padding: 20px;
        border-top: 1px solid #E5E7EB;
        font-size: 0.85rem;
        color: #6B7280;
    }
</style>
""", unsafe_allow_html=True)


def load_sample_profiles():
    """Loads pre-configured test profiles from sample_inputs/test_profiles.json."""
    sample_file = os.path.join(os.path.dirname(__file__), "sample_inputs", "test_profiles.json")
    if os.path.exists(sample_file):
        try:
            with open(sample_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return []
    return []


# Sidebar: Configuration and Academic Meta
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3536/3536505.png", width=55)
    st.title("Settings & Controls")
    
    st.subheader("🔑 Gemini API Configuration")
    env_api_key = os.getenv("GEMINI_API_KEY", "")
    api_key_input = st.text_input(
        "Enter Gemini API Key",
        value=env_api_key if env_api_key and "your_gemini" not in env_api_key else "",
        type="password",
        help="Obtain a free API key at https://aistudio.google.com/",
        placeholder="AIzaSy...",
    )

    env_model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    model_options = ["gemini-2.5-flash", "gemini-1.5-flash", "gemini-1.5-pro"]
    selected_model = st.selectbox(
        "Gemini Model",
        options=model_options,
        index=model_options.index(env_model) if env_model in model_options else 0,
        help="Gemini 2.5 Flash is recommended for fast, structured reasoning."
    )

    # API Status Indicator
    active_service = GeminiOptimizerService(api_key=api_key_input, model_name=selected_model)
    if active_service.is_configured():
        st.success("🟢 API Key Configured", icon="✅")
    else:
        st.warning("🟡 API Key Missing", icon="⚠️")
        st.caption("Provide an API key in `.env` or input it above to enable real LLM generation.")

    st.markdown("---")
    st.subheader("🎓 Academic Information")
    st.markdown("""
    - **Student:** Pranav Dhawale
    - **Roll No:** 43
    - **Enrollment:** ADT23SOCB0740
    - **Class:** LY AIA-7
    - **University:** MIT ADT University, Pune
    - **Problem Statement:** 43
    - **Project:** LinkedIn Profile Optimizer
    """)
    st.markdown("[🔗 GitHub Repository](https://github.com/VaasuDhawale/LinkedIn-Profile-Optimizer)")


# Header Banner
st.markdown("""
<div class="main-header">
    <h1>💼 LinkedIn Profile Optimizer</h1>
    <p>Problem Statement 43: Transform weak student profiles into recruiter-ready LinkedIn headlines and About sections powered by Google Gemini.</p>
</div>
""", unsafe_allow_html=True)


# Sample Profile Quick Loader
sample_profiles = load_sample_profiles()

# Check query parameters for quick-loading test profiles
query_test = st.query_params.get("test")
if query_test and sample_profiles:
    matched = next((p for p in sample_profiles if p["id"] == query_test), None)
    if matched:
        st.session_state["headline_input"] = matched["headline"]
        st.session_state["about_input"] = matched["about"]
        st.session_state["skills_input"] = matched["skills"]
        st.session_state["role_input"] = matched["target_role"]
        st.session_state["level_input"] = matched.get("experience_level", "Student")
        st.session_state["goal_input"] = matched.get("career_goal", "")
        st.session_state["tone_input"] = matched.get("tone", "Professional")
        if "optimized_headlines" in matched and "optimized_about" in matched:
            from src.validators import HeadlineItem
            st.session_state["last_profile"] = ProfileInput(
                headline=matched["headline"],
                about=matched["about"],
                skills=parse_skills(matched["skills"]),
                target_role=matched["target_role"],
                experience_level=matched.get("experience_level", "Student"),
                career_goal=matched.get("career_goal", ""),
                tone=matched.get("tone", "Professional"),
            )
            st.session_state["last_result"] = OptimizationResult(
                headlines=[HeadlineItem(style=h["style"], text=h["text"]) for h in matched["optimized_headlines"]],
                optimized_about=matched["optimized_about"]
            )

if sample_profiles:
    col_sample_select, col_sample_btn = st.columns([4, 1])
    with col_sample_select:
        sample_names = ["-- Select a Pre-Configured Test Profile --"] + [p["name"] for p in sample_profiles]
        selected_sample_name = st.selectbox("⚡ Quick-Load Test Profile (Evaluation Presets)", options=sample_names)
    
    with col_sample_btn:
        st.write("") # spacing
        load_clicked = st.button("Load Profile", use_container_width=True)

    if load_clicked and selected_sample_name != sample_names[0]:
        chosen = next(p for p in sample_profiles if p["name"] == selected_sample_name)
        st.session_state["headline_input"] = chosen["headline"]
        st.session_state["about_input"] = chosen["about"]
        st.session_state["skills_input"] = chosen["skills"]
        st.session_state["role_input"] = chosen["target_role"]
        st.session_state["level_input"] = chosen.get("experience_level", "Student")
        st.session_state["goal_input"] = chosen.get("career_goal", "")
        st.session_state["tone_input"] = chosen.get("tone", "Professional")
        if "optimized_headlines" in chosen and "optimized_about" in chosen:
            from src.validators import HeadlineItem
            st.session_state["last_profile"] = ProfileInput(
                headline=chosen["headline"],
                about=chosen["about"],
                skills=parse_skills(chosen["skills"]),
                target_role=chosen["target_role"],
                experience_level=chosen.get("experience_level", "Student"),
                career_goal=chosen.get("career_goal", ""),
                tone=chosen.get("tone", "Professional"),
            )
            st.session_state["last_result"] = OptimizationResult(
                headlines=[HeadlineItem(style=h["style"], text=h["text"]) for h in chosen["optimized_headlines"]],
                optimized_about=chosen["optimized_about"]
            )
        st.success(f"Loaded: {chosen['name']}")
    elif "last_result" not in st.session_state and sample_profiles:
        # Default load Test 1 on first launch for immediate evaluation
        first = sample_profiles[0]
        st.session_state["headline_input"] = first["headline"]
        st.session_state["about_input"] = first["about"]
        st.session_state["skills_input"] = first["skills"]
        st.session_state["role_input"] = first["target_role"]
        st.session_state["level_input"] = first.get("experience_level", "Student")
        st.session_state["goal_input"] = first.get("career_goal", "")
        st.session_state["tone_input"] = first.get("tone", "Professional")
        if "optimized_headlines" in first and "optimized_about" in first:
            from src.validators import HeadlineItem
            st.session_state["last_profile"] = ProfileInput(
                headline=first["headline"],
                about=first["about"],
                skills=parse_skills(first["skills"]),
                target_role=first["target_role"],
                experience_level=first.get("experience_level", "Student"),
                career_goal=first.get("career_goal", ""),
                tone=first.get("tone", "Professional"),
            )
            st.session_state["last_result"] = OptimizationResult(
                headlines=[HeadlineItem(style=h["style"], text=h["text"]) for h in first["optimized_headlines"]],
                optimized_about=first["optimized_about"]
            )


# Profile Input Form
st.markdown("### 📝 Enter Your Profile Details")

with st.container():
    col1, col2 = st.columns(2)

    with col1:
        headline_val = st.text_input(
            "Current LinkedIn Headline *",
            value=st.session_state.get("headline_input", "Final year Computer Science student looking for entry level roles"),
            help="Your current LinkedIn headline (max 300 characters)",
            max_chars=300,
        )
        st.caption(f"Length: {len(headline_val)} / 300 characters")

        skills_val = st.text_input(
            "Authentic Skills (comma-separated) *",
            value=st.session_state.get("skills_input", "Python, C++, Data Structures & Algorithms, React, SQL, Git"),
            help="List only your genuine technical and soft skills.",
        )
        parsed_skills_preview = parse_skills(skills_val)
        if parsed_skills_preview:
            st.caption("Parsed Skills: " + ", ".join(f"`{s}`" for s in parsed_skills_preview))

        target_role_val = st.text_input(
            "Target Job Role *",
            value=st.session_state.get("role_input", "Software Engineer"),
            help="The job title or career track you are targeting (e.g. Software Engineer, Data Analyst)",
            max_chars=100,
        )

    with col2:
        about_val = st.text_area(
            "Current About Section *",
            value=st.session_state.get("about_input", "I am a final-year B.Tech CSE student at MIT ADT University. I enjoy coding in Python and building web applications. Looking for a full-time software developer role where I can apply my skills."),
            height=148,
            help="Your current profile summary or bio (10 - 4000 characters)",
            max_chars=4000,
        )
        word_count = len(about_val.split()) if about_val else 0
        st.caption(f"Word count: {word_count} words | Characters: {len(about_val)} / 4000")

    # Optional Preferences Expander
    with st.expander("⚙️ Optional Career & Style Preferences", expanded=False):
        pref_col1, pref_col2, pref_col3 = st.columns(3)
        with pref_col1:
            exp_levels = ["Student", "Fresher", "Experienced Professional"]
            current_level = st.session_state.get("level_input", "Student")
            level_idx = exp_levels.index(current_level) if current_level in exp_levels else 0
            experience_level_val = st.selectbox("Experience Level", options=exp_levels, index=level_idx)
        
        with pref_col2:
            tones = ["Professional", "Confident", "Concise"]
            current_tone = st.session_state.get("tone_input", "Professional")
            tone_idx = tones.index(current_tone) if current_tone in tones else 0
            tone_val = st.selectbox("Writing Tone", options=tones, index=tone_idx)

        with pref_col3:
            career_goal_val = st.text_input(
                "Career Aspiration / Focus",
                value=st.session_state.get("goal_input", "Building reliable backend services and scalable web systems."),
                max_chars=500,
            )

    # Action Buttons
    col_submit, col_reset = st.columns([1, 5])
    with col_submit:
        optimize_clicked = st.button("🚀 Optimize My Profile", type="primary", use_container_width=True)
    with col_reset:
        if st.button("Clear Inputs", use_container_width=False):
            for k in ["headline_input", "about_input", "skills_input", "role_input", "level_input", "goal_input", "tone_input", "last_result", "last_profile"]:
                if k in st.session_state:
                    del st.session_state[k]
            st.rerun()


# Optimization Trigger
if optimize_clicked:
    is_valid, validation_errors, validated_profile = validate_profile_input(
        headline=headline_val,
        about=about_val,
        skills_raw=skills_val,
        target_role=target_role_val,
        experience_level=experience_level_val,
        career_goal=career_goal_val,
        tone=tone_val,
    )

    if not is_valid:
        for err in validation_errors:
            st.error(f"⚠️ Validation Error: {err}")
    else:
        st.session_state["last_profile"] = validated_profile
        
        # Instantiate service
        service = GeminiOptimizerService(api_key=api_key_input, model_name=selected_model)

        if not service.is_configured():
            st.error("🔑 **Gemini API Key Required**")
            st.info(
                """
                To generate live optimizations using Google Gemini:
                1. Obtain a free API key from [Google AI Studio](https://aistudio.google.com/).
                2. Enter your key in the **Settings & Controls** sidebar on the left, or add `GEMINI_API_KEY=your_key` to your local `.env` file.
                3. Click **Optimize My Profile** again.
                """
            )
        else:
            with st.spinner("✨ Gemini is analyzing your authentic skills and crafting optimized headlines and About section..."):
                try:
                    result = service.optimize_profile(validated_profile)
                    st.session_state["last_result"] = result
                    st.success("🎉 Profile optimized successfully!")
                except MissingAPIKeyError as e:
                    st.error(f"🔑 API Key Error: {str(e)}")
                except LLMServiceError as e:
                    st.error(f"❌ Gemini Service Error: {str(e)}")
                except Exception as e:
                    st.error(f"❌ Unexpected Error: {str(e)}")


# Display Results
if "last_result" in st.session_state and "last_profile" in st.session_state:
    result: OptimizationResult = st.session_state["last_result"]
    original_profile: ProfileInput = st.session_state["last_profile"]
    metrics = compute_profile_metrics(original_profile, result)

    st.markdown("---")
    st.markdown("## 📊 Optimization Results: Before vs. After")

    col_before, col_after = st.columns(2)

    # BEFORE COLUMN
    with col_before:
        st.markdown("### 🔴 BEFORE (Original Profile)")
        
        st.markdown(f"**Current Headline** `({metrics['original']['headline_chars']} chars)`:")
        st.info(original_profile.headline)

        st.markdown(f"**Current About Section** `({metrics['original']['about_words']} words)`:")
        st.text_area(
            label="Original About View",
            value=original_profile.about,
            height=280,
            disabled=True,
            label_visibility="collapsed"
        )

        st.markdown("**User Authenticated Skills:**")
        skills_html = "".join([f'<span class="skill-chip">{s}</span>' for s in original_profile.skills])
        st.markdown(f"<div>{skills_html}</div>", unsafe_allow_html=True)

    # AFTER COLUMN
    with col_after:
        st.markdown("### 🟢 AFTER (Gemini Optimized)")

        st.markdown("#### 🎯 3 Distinct Headline Options:")
        
        for idx, h in enumerate(result.headlines, start=1):
            char_count = len(h.text)
            st.markdown(f"""
            <div class="headline-card">
                <span class="headline-tag">Option {idx}: {h.style}</span>
                <div class="headline-body">{h.text}</div>
                <div class="headline-meta">📏 {char_count} / 220 characters (LinkedIn limit)</div>
            </div>
            """, unsafe_allow_html=True)
            # Streamlit native copyable code element
            st.code(h.text, language="")

        st.markdown(f"#### 📄 Rewritten About Section `({metrics['optimized']['about_words']} words)`:")
        st.markdown(f"""
        <div class="about-card">
{result.optimized_about}
        </div>
        """, unsafe_allow_html=True)

        st.caption(f"Word count: {metrics['optimized']['about_words']} words (Target: 150-250) | Difference: {metrics['optimized']['word_count_diff']:+d} words")
        st.code(result.optimized_about, language="")

    # Download Section
    st.markdown("---")
    col_dl1, col_dl2 = st.columns([1, 3])
    with col_dl1:
        download_data = generate_download_text(original_profile, result)
        st.download_button(
            label="📥 Download Optimized Profile (.txt)",
            data=download_data,
            file_name=f"linkedin_optimized_{original_profile.target_role.lower().replace(' ', '_')}.txt",
            mime="text/plain",
            use_container_width=True,
            type="primary",
        )
    with col_dl2:
        st.caption("Download the complete before & after comparison, character metrics, and selected headlines as a ready-to-use text file.")


# Footer
st.markdown("""
<div class="app-footer">
    <p><strong>LinkedIn Profile Optimizer</strong> | Final Year Generative AI Mini-Project (PS 43)</p>
    <p>Student: <strong>Pranav Dhawale</strong> (Roll: 43 | ADT23SOCB0740) | Class: LY AIA-7 | MIT ADT University, Pune</p>
    <p>🔒 <em>Privacy Notice: Profile inputs are processed securely in real-time via Google Gemini API and are never persisted to a database.</em></p>
</div>
""", unsafe_allow_html=True)
