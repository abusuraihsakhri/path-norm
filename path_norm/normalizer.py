"""
normalizer.py
Core logic for calling Claude API and normalizing pathology terminology.
"""

import os
import json
from typing import Optional
import httpx


ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
MODEL = "claude-opus-4-20250514"

SYSTEM_PROMPT = """You are a pathology terminology expert. Your task is to normalize free-text pathology findings to WHO/SNOMED-aligned standard terms.

For each input, return a JSON object with this exact structure:
{
  "input": "<original text>",
  "normalized_terms": [
    {
      "original_fragment": "<the fragment you are normalizing>",
      "normalized": "<WHO/SNOMED standard term>",
      "confidence": "high" | "moderate" | "low",
      "ambiguous": true | false,
      "notes": "<optional short note about the normalization or ambiguity>"
    }
  ],
  "overall_confidence": "high" | "moderate" | "low",
  "flags": ["<any warnings, e.g. ambiguous term, context-dependent, no standard exists>"]
}

Rules:
- Use WHO Classification of Tumours terminology where applicable.
- Use SNOMED CT preferred terms where WHO terms don't apply.
- If a term is ambiguous without more context, set ambiguous to true and explain in notes.
- If no standard term exists, set normalized to the closest accepted synonym and flag it.
- Return ONLY valid JSON. No markdown fences, no preamble, no explanation outside the JSON.
"""


def get_api_key() -> str:
    """Retrieve the Anthropic API key from environment."""
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise EnvironmentError(
            "ANTHROPIC_API_KEY environment variable not set.\n"
            "Export it with: export ANTHROPIC_API_KEY=your_key_here"
        )
    return key


def normalize_text(
    text: str,
    timeout: int = 30,
) -> dict:
    """
    Send pathology text to Claude API and return normalized terminology as a dict.

    Args:
        text: Free-text pathology finding(s) to normalize.
        timeout: HTTP request timeout in seconds.

    Returns:
        Parsed JSON response dict from the model.

    Raises:
        httpx.HTTPStatusError: On non-2xx API response.
        json.JSONDecodeError: If model returns malformed JSON.
        EnvironmentError: If API key is missing.
    """
    api_key = get_api_key()

    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }

    payload = {
        "model": MODEL,
        "max_tokens": 2048,
        "system": SYSTEM_PROMPT,
        "messages": [
            {
                "role": "user",
                "content": f"Normalize the following pathology text:\n\n{text}",
            }
        ],
    }

    with httpx.Client(timeout=timeout) as client:
        response = client.post(ANTHROPIC_API_URL, headers=headers, json=payload)
        response.raise_for_status()

    data = response.json()
    raw_text = data["content"][0]["text"].strip()

    # Strip any accidental markdown fences
    if raw_text.startswith("```"):
        raw_text = raw_text.split("```")[1]
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]

    return json.loads(raw_text.strip())


def normalize_batch(texts: list[str], timeout: int = 30) -> list[dict]:
    """
    Normalize a list of pathology text strings, one by one.

    Args:
        texts: List of free-text pathology findings.
        timeout: HTTP request timeout per call in seconds.

    Returns:
        List of parsed result dicts in the same order as input.
    """
    return [normalize_text(t, timeout=timeout) for t in texts]
