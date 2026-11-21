"""
validators.py - Input and Output validation for LinkedIn Profile Optimizer.
"""

from typing import List, Optional, Tuple
from pydantic import BaseModel, Field, field_validator


class ProfileInput(BaseModel):
    """Validated input model representing user profile data."""
    headline: str = Field(..., min_length=3, max_length=300, description="Current LinkedIn headline")
    about: str = Field(..., min_length=10, max_length=4000, description="Current About section")
    skills: List[str] = Field(..., min_length=1, max_length=50, description="List of authenticated skills")
    target_role: str = Field(..., min_length=2, max_length=100, description="Desired target job role")
    experience_level: str = Field(default="Student", description="Student / Fresher / Experienced Professional")
    career_goal: Optional[str] = Field(default="", max_length=500, description="Optional career aspiration")
    tone: str = Field(default="Professional", description="Preferred writing tone: Professional / Confident / Concise")

    @field_validator("skills")
    @classmethod
    def validate_skills_list(cls, v: List[str]) -> List[str]:
        cleaned = [s.strip() for s in v if s and s.strip()]
        if not cleaned:
            raise ValueError("At least one valid skill is required.")
        return cleaned


class HeadlineItem(BaseModel):
    """Single LinkedIn headline option."""
    style: str = Field(..., description="Style category: Professional, Skills-Focused, or Career-Growth")
    text: str = Field(..., min_length=5, max_length=300, description="Headline text (target max 220 chars for LinkedIn)")


class OptimizationResult(BaseModel):
    """Structured response model for Gemini output."""
    headlines: List[HeadlineItem] = Field(..., min_length=3, max_length=3, description="Exactly 3 distinct headlines")
    optimized_about: str = Field(..., min_length=10, max_length=4000, description="Rewritten LinkedIn About section")


def parse_skills(raw_skills: str) -> List[str]:
    """
    Parses comma-separated or newline-separated skills string into a deduplicated list.
    Preserves original capitalization for first occurrence.
    """
    if not raw_skills:
        return []
    
    delimiters = [",", "\n", ";", "|"]
    processed = raw_skills
    for d in delimiters[1:]:
        processed = processed.replace(d, ",")
    
    parts = [p.strip() for p in processed.split(",") if p.strip()]
    
    seen = set()
    unique_skills = []
    for item in parts:
        item_lower = item.lower()
        if item_lower not in seen and len(item) <= 60:
            seen.add(item_lower)
            unique_skills.append(item)
    
    return unique_skills[:50]


def validate_profile_input(
    headline: str,
    about: str,
    skills_raw: str,
    target_role: str,
    experience_level: str = "Student",
    career_goal: str = "",
    tone: str = "Professional"
) -> Tuple[bool, List[str], Optional[ProfileInput]]:
    """
    Performs comprehensive validation on user inputs before invoking LLM.
    Returns (is_valid, error_messages, ProfileInput object).
    """
    errors: List[str] = []
    
    # 1. Headline validation
    clean_headline = (headline or "").strip()
    if not clean_headline:
        errors.append("Current headline is required.")
    elif len(clean_headline) < 3:
        errors.append("Current headline must be at least 3 characters.")
    elif len(clean_headline) > 300:
        errors.append("Current headline exceeds maximum length of 300 characters.")

    # 2. About section validation
    clean_about = (about or "").strip()
    if not clean_about:
        errors.append("Current About section is required.")
    elif len(clean_about) < 10:
        errors.append("Current About section must be at least 10 characters.")
    elif len(clean_about) > 4000:
        errors.append("Current About section exceeds maximum length of 4000 characters.")

    # 3. Skills validation
    parsed_skills = parse_skills(skills_raw)
    if not parsed_skills:
        errors.append("Please provide at least one relevant skill (comma-separated).")

    # 4. Target role validation
    clean_role = (target_role or "").strip()
    if not clean_role:
        errors.append("Target job role is required.")
    elif len(clean_role) < 2:
        errors.append("Target job role must be at least 2 characters.")
    elif len(clean_role) > 100:
        errors.append("Target job role exceeds maximum length of 100 characters.")

    # 5. Experience level & tone normalization
    valid_levels = ["Student", "Fresher", "Experienced Professional"]
    clean_level = experience_level if experience_level in valid_levels else "Student"

    valid_tones = ["Professional", "Confident", "Concise"]
    clean_tone = tone if tone in valid_tones else "Professional"

    clean_goal = (career_goal or "").strip()
    if len(clean_goal) > 500:
        errors.append("Career goal exceeds maximum length of 500 characters.")

    if errors:
        return False, errors, None

    try:
        profile_obj = ProfileInput(
            headline=clean_headline,
            about=clean_about,
            skills=parsed_skills,
            target_role=clean_role,
            experience_level=clean_level,
            career_goal=clean_goal,
            tone=clean_tone
        )
        return True, [], profile_obj
    except Exception as e:
        return False, [str(e)], None


def validate_optimization_result(result: OptimizationResult) -> Tuple[bool, List[str]]:
    """
    Validates LLM optimization output against LinkedIn requirements.
    Ensures 3 distinct headlines under 220 chars and non-empty about section.
    """
    errors: List[str] = []
    
    if len(result.headlines) != 3:
        errors.append(f"Expected exactly 3 headlines, but received {len(result.headlines)}.")

    for idx, h in enumerate(result.headlines, start=1):
        if not h.text or not h.text.strip():
            errors.append(f"Headline {idx} is empty.")
        elif len(h.text) > 220:
            errors.append(f"Headline {idx} ({h.style}) exceeds LinkedIn's 220 character limit ({len(h.text)} chars).")

    if not result.optimized_about or not result.optimized_about.strip():
        errors.append("Optimized About section is empty.")
    elif len(result.optimized_about) < 50:
        errors.append("Optimized About section is too short (less than 50 characters).")

    return len(errors) == 0, errors
