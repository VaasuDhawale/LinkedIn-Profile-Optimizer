"""
llm_service.py - Google Gemini API integration using google-genai SDK.
"""

import os
import json
from typing import Optional, List
from dotenv import load_dotenv

from google import genai
from google.genai import types
from google.genai.errors import APIError

from src.validators import (
    ProfileInput,
    OptimizationResult,
    HeadlineItem,
    validate_optimization_result,
)
from src.prompts import (
    SYSTEM_INSTRUCTION,
    build_user_prompt,
    build_recovery_prompt,
)

# Load environment variables from .env if present
load_dotenv()


class LLMServiceError(Exception):
    """Base exception for LLM service issues."""
    pass


class MissingAPIKeyError(LLMServiceError):
    """Raised when GEMINI_API_KEY is missing or invalid."""
    pass


class GeminiOptimizerService:
    """
    Production-ready backend service wrapping Google Gemini via google-genai SDK.
    """

    DEFAULT_MODEL = "gemini-2.5-flash"
    FALLBACK_MODELS = ["gemini-2.5-flash", "gemini-1.5-flash"]

    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        """
        Initializes the service with API key and model selection.
        Prioritizes explicitly passed keys, then environment variables.
        """
        self.api_key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
        self.model_name = (model_name or os.getenv("GEMINI_MODEL", self.DEFAULT_MODEL)).strip()

    def is_configured(self) -> bool:
        """Checks if a non-placeholder API key is available."""
        if not self.api_key:
            return False
        if "your_gemini_api_key" in self.api_key.lower():
            return False
        return len(self.api_key) > 10

    def _get_client(self) -> genai.Client:
        """Instantiates google-genai client."""
        if not self.is_configured():
            raise MissingAPIKeyError(
                "Gemini API key is not configured. Please add your GEMINI_API_KEY in the '.env' file "
                "or input it in the sidebar settings. You can generate a free key at https://aistudio.google.com/"
            )
        return genai.Client(api_key=self.api_key)

    def optimize_profile(self, profile: ProfileInput) -> OptimizationResult:
        """
        Sends structured optimization prompt to Gemini and returns validated OptimizationResult.
        Includes automatic fallback and single-turn recovery on malformed output.
        """
        client = self._get_client()
        user_prompt = build_user_prompt(profile)

        models_to_try = [self.model_name]
        for m in self.FALLBACK_MODELS:
            if m not in models_to_try:
                models_to_try.append(m)

        last_error: Optional[Exception] = None

        for model in models_to_try:
            try:
                return self._call_model_with_recovery(client, model, user_prompt)
            except MissingAPIKeyError:
                raise
            except Exception as e:
                last_error = e
                # If model is not found or quota exceeded, try fallback model
                continue

        # If all model attempts failed
        error_msg = str(last_error) if last_error else "Unknown error invoking Gemini API."
        if "RESOURCE_EXHAUSTED" in error_msg or "429" in error_msg:
            raise LLMServiceError("Gemini API rate limit or quota exceeded. Please wait a moment before trying again.")
        elif "API_KEY_INVALID" in error_msg or "401" in error_msg or "403" in error_msg:
            raise MissingAPIKeyError("The provided Gemini API key is invalid or unauthorized. Please check your key at https://aistudio.google.com/")
        else:
            raise LLMServiceError(f"Failed to generate optimization from Gemini: {error_msg}")

    def _call_model_with_recovery(
        self, client: genai.Client, model: str, prompt_text: str
    ) -> OptimizationResult:
        """
        Calls Gemini API with structured response schema and executes a 1-turn retry if needed.
        """
        config = types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            response_mime_type="application/json",
            response_schema=OptimizationResult,
            temperature=0.7,
        )

        response = client.models.generate_content(
            model=model,
            contents=prompt_text,
            config=config,
        )

        raw_text = response.text or ""

        # Step 1: Try direct parsing
        result, parse_err = self._parse_json_result(raw_text)
        if result:
            return self._sanitize_result(result)

        # Step 2: One controlled recovery attempt
        recovery_prompt = build_recovery_prompt(raw_text, parse_err)
        recovery_response = client.models.generate_content(
            model=model,
            contents=recovery_prompt,
            config=config,
        )

        recovered_result, rec_err = self._parse_json_result(recovery_response.text or "")
        if recovered_result:
            return self._sanitize_result(recovered_result)

        raise LLMServiceError(f"Model returned invalid structured output after recovery: {rec_err}")

    def _parse_json_result(self, raw_text: str) -> tuple[Optional[OptimizationResult], str]:
        """Safely parses raw text into OptimizationResult."""
        if not raw_text.strip():
            return None, "Empty response received from LLM."

        # Strip potential markdown formatting if returned
        text = raw_text.strip()
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()

        try:
            data = json.loads(text)
            parsed = OptimizationResult.model_validate(data)
            is_valid, validation_errors = validate_optimization_result(parsed)
            if not is_valid:
                return None, "; ".join(validation_errors)
            return parsed, ""
        except Exception as e:
            return None, f"JSON/Schema validation failed: {str(e)}"

    def _sanitize_result(self, result: OptimizationResult) -> OptimizationResult:
        """
        Enforces boundary conditions (e.g., truncating headline at 220 chars safely).
        """
        sanitized_headlines: List[HeadlineItem] = []
        for h in result.headlines:
            clean_text = h.text.strip()
            if len(clean_text) > 220:
                # Trim cleanly at last space before 220 chars
                trimmed = clean_text[:217]
                last_space = trimmed.rfind(" ")
                if last_space > 180:
                    clean_text = trimmed[:last_space] + "..."
                else:
                    clean_text = clean_text[:217] + "..."
            sanitized_headlines.append(HeadlineItem(style=h.style, text=clean_text))

        return OptimizationResult(
            headlines=sanitized_headlines,
            optimized_about=result.optimized_about.strip(),
        )
