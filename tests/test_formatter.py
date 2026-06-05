"""
tests/test_formatter.py
Unit tests for the formatter module — no API calls required.
"""

import pytest
from path_norm.formatter import format_markdown, format_plain


SAMPLE_RESULT = {
    "input": "moderately differentiated adenocarcinoma with mucinous features",
    "normalized_terms": [
        {
            "original_fragment": "moderately differentiated adenocarcinoma with mucinous features",
            "normalized": "Adenocarcinoma, mucinous, grade 2 (WHO)",
            "confidence": "high",
            "ambiguous": False,
            "notes": "Mapped to WHO 5th edition terminology.",
        }
    ],
    "overall_confidence": "high",
    "flags": [],
}

AMBIGUOUS_RESULT = {
    "input": "MS lesion",
    "normalized_terms": [
        {
            "original_fragment": "MS",
            "normalized": "Multiple sclerosis",
            "confidence": "low",
            "ambiguous": True,
            "notes": "MS could refer to multiple sclerosis or mitral stenosis. Context required.",
        }
    ],
    "overall_confidence": "low",
    "flags": ["Ambiguous abbreviation: MS — clinical context required for accurate normalization."],
}


class TestFormatMarkdown:
    def test_contains_input(self):
        md = format_markdown(SAMPLE_RESULT)
        assert "moderately differentiated adenocarcinoma" in md

    def test_contains_normalized_term(self):
        md = format_markdown(SAMPLE_RESULT)
        assert "Adenocarcinoma, mucinous, grade 2" in md

    def test_contains_confidence(self):
        md = format_markdown(SAMPLE_RESULT)
        assert "HIGH" in md

    def test_flags_shown_when_present(self):
        md = format_markdown(AMBIGUOUS_RESULT)
        assert "Ambiguous abbreviation" in md

    def test_no_flags_section_when_empty(self):
        md = format_markdown(SAMPLE_RESULT)
        assert "Flags" not in md

    def test_ambiguous_yes(self):
        md = format_markdown(AMBIGUOUS_RESULT)
        assert "Yes" in md


class TestFormatPlain:
    def test_contains_input(self):
        plain = format_plain(SAMPLE_RESULT)
        assert "moderately differentiated" in plain

    def test_contains_normalized(self):
        plain = format_plain(SAMPLE_RESULT)
        assert "Adenocarcinoma, mucinous" in plain

    def test_flags_shown(self):
        plain = format_plain(AMBIGUOUS_RESULT)
        assert "Ambiguous abbreviation" in plain

    def test_ambiguous_no(self):
        plain = format_plain(SAMPLE_RESULT)
        assert "No" in plain
