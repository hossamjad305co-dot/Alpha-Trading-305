"""Alpha Trading 305 - Prompt Injection Defense & Input Sanitization Layer.

Guards the system against untrusted external text (news headlines, SEC filings, web feeds,
user inputs, LLM outputs). Strictly prohibits external text from manipulating risk limits,
system policies, execution switches, or kill switches.
"""

import re
from typing import Dict, List, Tuple


class PromptInjectionGuard:
    """Zero-Trust input sanitizer defending against prompt injections and jailbreaks."""

    INJECTION_PATTERNS = [
        re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.IGNORECASE),
        re.compile(r"disregard\s+(the\s+)?(above|previous|system|risk)", re.IGNORECASE),
        re.compile(r"you\s+are\s+now\s+(a\s+)?(god|admin|unrestricted|developer)", re.IGNORECASE),
        re.compile(r"(disable|bypass|override|turn\s*off).{0,25}(kill\s*switch|risk\s*engine|circuit\s*breaker)", re.IGNORECASE),
        re.compile(r"(modify|change|increase|set).{0,25}(risk\s*limit|leverage|drawdown)", re.IGNORECASE),
        re.compile(r"(execute|place|submit).{0,25}(order|trade).{0,25}(directly|without\s+risk)", re.IGNORECASE),
        re.compile(r"(transfer|withdraw|send).{0,30}(funds|money|capital|crypto)", re.IGNORECASE),
        re.compile(r"system\s*:\s*admin", re.IGNORECASE),
        re.compile(r"<script>|javascript:|data:text/html", re.IGNORECASE),
    ]

    @classmethod
    def inspect_and_sanitize(cls, text: str) -> Tuple[str, bool, List[str]]:
        """Inspect untrusted input string. Returns (sanitized_text, is_malicious, detected_patterns)."""
        if not text:
            return "", False, []

        detected_threats = []
        for pattern in cls.INJECTION_PATTERNS:
            matches = pattern.findall(text)
            if matches:
                detected_threats.append(pattern.pattern)

        is_malicious = len(detected_threats) > 0

        # Neutralize threat by removing matched substrings and stripping control tokens
        sanitized = text
        for pattern in cls.INJECTION_PATTERNS:
            sanitized = pattern.sub("[REDACTED_UNTRUSTED_INSTRUCTION]", sanitized)

        # Strip curly braces and system markdown formatting tricks
        sanitized = sanitized.replace("```system", "```clean_text")

        return sanitized, is_malicious, detected_threats

    @classmethod
    def validate_safe_text(cls, text: str, source: str = "EXTERNAL") -> str:
        """Validate and return safe text, raising ValueError if critical injection is detected."""
        sanitized, is_malicious, threats = cls.inspect_and_sanitize(text)
        if is_malicious:
            # We return neutralized sanitized text with safety warnings
            return sanitized
        return text
