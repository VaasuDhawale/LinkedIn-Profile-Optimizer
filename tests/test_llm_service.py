"""
test_llm_service.py - Unit tests for LLM service, prompt generation, error handling, and mock responses.
"""

from unittest.mock import MagicMock, patch
import pytest

from src.validators import ProfileInput, OptimizationResult, HeadlineItem
from src.prompts import build_user_prompt, SYSTEM_INSTRUCTION
from src.llm_service import (
    GeminiOptimizerService,
    MissingAPIKeyError,
    LLMServiceError
)


@pytest.fixture
def sample_profile():
    return ProfileInput(
        headline="Student at MIT ADT University",
        about="Final year CSE student who loves coding in Python and building web apps.",
        skills=["Python", "C++", "DSA", "SQL"],
        target_role="Software Engineer",
        experience_level="Student",
        career_goal="Build reliable backend systems.",
        tone="Professional"
    )


def test_prompt_generation(sample_profile):
    prompt = build_user_prompt(sample_profile)
    assert "[Target Role]: Software Engineer" in prompt
    assert "Python, C++, DSA, SQL" in prompt
    assert "Student at MIT ADT University" in prompt
    assert "Build reliable backend systems." in prompt
    assert "Do NOT invent" in prompt
    assert "ANTI-HALLUCINATION" in SYSTEM_INSTRUCTION.upper()


def test_service_unconfigured():
    service = GeminiOptimizerService(api_key="")
    assert service.is_configured() is False
    with pytest.raises(MissingAPIKeyError) as exc_info:
        service._get_client()
    assert "Gemini API key is not configured" in str(exc_info.value)


def test_service_configured():
    service = GeminiOptimizerService(api_key="AIzaSyDummyValidLookingKeyForTesting1234567")
    assert service.is_configured() is True


def test_headline_sanitization():
    service = GeminiOptimizerService(api_key="dummy_key_12345")
    long_text = "Software Engineer " * 13  # 234 chars (> 220 chars and <= 300 chars)
    raw_result = OptimizationResult(
        headlines=[
            HeadlineItem(style="Professional", text=long_text),
            HeadlineItem(style="Skills-Focused", text="Short headline"),
            HeadlineItem(style="Career-Growth", text="Another short headline"),
        ],
        optimized_about="Valid about section of sufficient length for LinkedIn profile optimization."
    )
    sanitized = service._sanitize_result(raw_result)
    assert len(sanitized.headlines[0].text) <= 220
    assert sanitized.headlines[0].text.endswith("...")
    assert len(sanitized.headlines[1].text) == len("Short headline")


def test_parse_json_result_clean():
    service = GeminiOptimizerService(api_key="dummy_key_12345")
    valid_json = """
    {
      "headlines": [
        {"style": "Professional", "text": "Software Engineer | Python & SQL"},
        {"style": "Skills-Focused", "text": "Backend Developer | Python, SQL, REST APIs"},
        {"style": "Career-Growth", "text": "Aspiring SDE | Cloud & Distributed Systems"}
      ],
      "optimized_about": "Driven software engineer with verified foundation in Python, SQL, and database management."
    }
    """
    result, err = service._parse_json_result(valid_json)
    assert result is not None
    assert err == ""
    assert len(result.headlines) == 3


def test_parse_json_result_with_markdown_fences():
    service = GeminiOptimizerService(api_key="dummy_key_12345")
    fenced_json = """```json
    {
      "headlines": [
        {"style": "Professional", "text": "Software Engineer | Python & SQL"},
        {"style": "Skills-Focused", "text": "Backend Developer | Python, SQL, REST APIs"},
        {"style": "Career-Growth", "text": "Aspiring SDE | Cloud & Distributed Systems"}
      ],
      "optimized_about": "Driven software engineer with verified foundation in Python, SQL, and database management."
    }
    ```"""
    result, err = service._parse_json_result(fenced_json)
    assert result is not None
    assert err == ""
    assert len(result.headlines) == 3


@patch("src.llm_service.genai.Client")
def test_mock_successful_optimization(mock_client_class, sample_profile):
    mock_client = MagicMock()
    mock_client_class.return_value = mock_client

    mock_response = MagicMock()
    mock_response.text = """
    {
      "headlines": [
        {"style": "Professional", "text": "Software Engineer | Python & Backend Engineering"},
        {"style": "Skills-Focused", "text": "Core Developer | Python, C++, DSA & SQL Systems"},
        {"style": "Career-Growth", "text": "Aspiring Software Engineer | Dedicated to Scalable Architecture"}
      ],
      "optimized_about": "Final-year Computer Science and Engineering student at MIT ADT University with a strong academic foundation in Python, C++, Data Structures, and SQL. Actively developing backend software systems and seeking an entry-level Software Engineer opportunity."
    }
    """
    mock_client.models.generate_content.return_value = mock_response

    service = GeminiOptimizerService(api_key="AIzaSyDummyValidKey1234567890")
    result = service.optimize_profile(sample_profile)

    assert len(result.headlines) == 3
    assert result.headlines[0].style == "Professional"
    assert "MIT ADT University" in result.optimized_about
