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
