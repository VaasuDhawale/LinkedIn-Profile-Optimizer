"""
test_output_formatter.py - Unit tests for metrics computation and export generator.
"""

from src.validators import ProfileInput, OptimizationResult, HeadlineItem
from src.output_formatter import compute_profile_metrics, generate_download_text


def test_compute_profile_metrics():
    original = ProfileInput(
        headline="Student looking for job",
        about="I am a student who knows python and sql.",
        skills=["Python", "SQL"],
        target_role="Data Analyst",
    )
    optimized = OptimizationResult(
        headlines=[
            HeadlineItem(style="Professional", text="Aspiring Data Analyst | Python, SQL & Business Intelligence"),
            HeadlineItem(style="Skills-Focused", text="Data Analyst | SQL Querying, Python Analysis & Dashboards"),
            HeadlineItem(style="Career-Growth", text="Junior Data Analyst | Transforming Raw Data into Strategic Insights"),
        ],
        optimized_about="Analytical graduate with foundational expertise in SQL querying and Python data analysis. "
                        "Dedicated to transforming complex datasets into meaningful business insights.",
    )

    metrics = compute_profile_metrics(original, optimized)

    assert metrics["original"]["headline_chars"] == len(original.headline)
    assert metrics["original"]["about_words"] == 9
    assert len(metrics["optimized"]["headlines"]) == 3
    assert metrics["optimized"]["headlines"][0]["style"] == "Professional"
    assert metrics["optimized"]["headlines"][0]["remaining_chars"] >= 0
    assert metrics["optimized"]["word_count_diff"] > 0


def test_generate_download_text():
    original = ProfileInput(
        headline="Student at MIT ADT",
        about="Interested in software development roles.",
        skills=["Python", "React", "Docker"],
        target_role="Software Engineer",
        experience_level="Student",
        tone="Professional"
    )
    optimized = OptimizationResult(
        headlines=[
            HeadlineItem(style="Professional", text="Software Engineer | Python, React & Cloud"),
            HeadlineItem(style="Skills-Focused", text="Full-Stack Engineer | Python, React, Docker"),
            HeadlineItem(style="Career-Growth", text="Aspiring Software Engineer | Scalable Web Solutions"),
        ],
        optimized_about="Passionate software engineer building modern web applications with Python and React.",
    )

    download_content = generate_download_text(original, optimized)

    assert "LINKEDIN PROFILE OPTIMIZER - OPTIMIZED PROFILE EXPORT" in download_content
    assert "Software Engineer" in download_content
    assert "SECTION 1: OPTIMIZED LINKEDIN HEADLINES" in download_content
    assert "SECTION 2: REWRITTEN ABOUT SECTION" in download_content
    assert "SECTION 3: ORIGINAL PROFILE (BEFORE OPTIMIZATION)" in download_content
    assert "Pranav Dhawale" in download_content
    assert "ADT23SOCB0740" in download_content
    assert "https://github.com/VaasuDhawale/LinkedIn-Profile-Optimizer" in download_content
