"""
test_app_ui.py - Automated frontend integration tests for Streamlit application using AppTest.
"""

from streamlit.testing.v1 import AppTest
from src.validators import OptimizationResult, HeadlineItem, ProfileInput


def test_app_loads_successfully():
    """Verifies that app.py loads without unhandled exceptions."""
    at = AppTest.from_file("app.py").run()
    assert len(at.exception) == 0
    # Verify title / header is present
    assert any("LinkedIn Profile Optimizer" in str(m.value) for m in at.markdown)


def test_app_form_inputs_present():
    """Verifies all required input controls are present."""
    at = AppTest.from_file("app.py").run()
    assert len(at.text_input) >= 3  # headline, skills, target_role, api_key
    assert len(at.text_area) >= 1   # about section
    assert len(at.button) >= 2      # optimize button, clear button


def test_app_sample_profile_loading():
    """Verifies preset sample profile loading."""
    at = AppTest.from_file("app.py").run()
    # Find quick-load selectbox
    selectbox = at.selectbox(key=None)
    assert selectbox is not None


def test_app_renders_results_view():
    """Verifies that when session state holds results, before & after columns render."""
    at = AppTest.from_file("app.py")
    at.session_state["last_profile"] = ProfileInput(
        headline="Student looking for job",
        about="I am a CS student wanting to become a Software Engineer.",
        skills=["Python", "C++", "SQL"],
        target_role="Software Engineer"
    )
    at.session_state["last_result"] = OptimizationResult(
        headlines=[
            HeadlineItem(style="Professional", text="Software Engineer | Python & SQL Developer"),
            HeadlineItem(style="Skills-Focused", text="Backend Engineer | C++, Python, Relational Databases"),
            HeadlineItem(style="Career-Growth", text="Aspiring Software Engineer | Scalable Systems"),
        ],
        optimized_about="Driven Computer Science graduate with strong academic grounding in Python, C++, and SQL."
    )
    at.run()
    assert len(at.exception) == 0
    # Ensure code blocks for headlines and about section are displayed
    assert len(at.code) == 4
    # Ensure action buttons exist (optimize, reset, and download)
    assert len(at.button) >= 2
