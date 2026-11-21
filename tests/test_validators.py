"""
test_validators.py - Unit tests for input and output validation rules.
"""

import pytest
from src.validators import (
    parse_skills,
    validate_profile_input,
    validate_optimization_result,
    ProfileInput,
    OptimizationResult,
    HeadlineItem
)


def test_parse_skills_basic():
    raw = "Python, C++, SQL, Git"
    skills = parse_skills(raw)
    assert skills == ["Python", "C++", "SQL", "Git"]


def test_parse_skills_delimiters_and_duplicates():
    raw = "Python; c++; python | React\nDocker, SQL, react"
    skills = parse_skills(raw)
    assert skills == ["Python", "c++", "React", "Docker", "SQL"]


def test_parse_skills_empty():
    assert parse_skills("") == []
    assert parse_skills("   ,,  \n ") == []


def test_validate_profile_input_valid():
    is_valid, errors, obj = validate_profile_input(
        headline="Final Year Computer Science Engineering Student",
        about="Passionate software engineering student with academic project experience.",
        skills_raw="Python, Django, PostgreSQL, Docker",
        target_role="Software Engineer",
        experience_level="Student",
        career_goal="Build scalable cloud services.",
        tone="Professional"
    )
    assert is_valid is True
    assert len(errors) == 0
    assert isinstance(obj, ProfileInput)
    assert obj.target_role == "Software Engineer"
    assert "Python" in obj.skills


def test_validate_profile_input_missing_fields():
    is_valid, errors, obj = validate_profile_input(
        headline="",
        about="",
        skills_raw="",
        target_role="",
    )
    assert is_valid is False
    assert obj is None
    assert any("Current headline is required" in e for e in errors)
    assert any("Current About section is required" in e for e in errors)
    assert any("at least one relevant skill" in e for e in errors)
    assert any("Target job role is required" in e for e in errors)


def test_validate_profile_input_length_boundaries():
    # Headline too short
    is_valid, errors, _ = validate_profile_input("Hi", "A" * 50, "Python", "Dev")
    assert is_valid is False
    assert any("headline must be at least 3 characters" in e for e in errors)

    # Headline too long (> 300)
    is_valid, errors, _ = validate_profile_input("H" * 305, "A" * 50, "Python", "Dev")
    assert is_valid is False
    assert any("exceeds maximum length of 300" in e for e in errors)


def test_validate_optimization_result_valid():
    result = OptimizationResult(
        headlines=[
            HeadlineItem(style="Professional", text="Software Engineer | Python & Cloud"),
            HeadlineItem(style="Skills-Focused", text="Backend Developer | Python, SQL, REST APIs"),
            HeadlineItem(style="Career-Growth", text="Aspiring SDE | Building Scalable Distributed Systems"),
        ],
        optimized_about="Passionate engineer with a strong track record in developing web applications." * 3
    )
    is_valid, errors = validate_optimization_result(result)
    assert is_valid is True
    assert len(errors) == 0


def test_validate_optimization_result_headline_too_long():
    result = OptimizationResult(
        headlines=[
            HeadlineItem(style="Professional", text="A" * 225),  # Exceeds 220 chars
            HeadlineItem(style="Skills-Focused", text="Backend Developer"),
            HeadlineItem(style="Career-Growth", text="Aspiring SDE"),
        ],
        optimized_about="A" * 100
    )
    is_valid, errors = validate_optimization_result(result)
    assert is_valid is False
    assert any("exceeds LinkedIn's 220 character limit" in e for e in errors)


def test_validate_optimization_result_empty_about():
    result = OptimizationResult(
        headlines=[
            HeadlineItem(style="Professional", text="Software Engineer"),
            HeadlineItem(style="Skills-Focused", text="Backend Developer"),
            HeadlineItem(style="Career-Growth", text="Aspiring SDE"),
        ],
        optimized_about="Short text under 50 chars"
    )
    is_valid, errors = validate_optimization_result(result)
    assert is_valid is False
    assert any("too short" in e for e in errors)
