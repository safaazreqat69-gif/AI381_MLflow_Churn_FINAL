
"""Lab 6 guardrails: validate user input before it reaches the model.

Rules:
  1. Size and privacy: reject oversized input or personal data.
  2. Prompt injection: reject attempts to override instructions,
     reveal hidden prompts, bypass safety, or manipulate the agent.

Includes English and Arabic injection detection.
"""

import re
from dataclasses import dataclass

MAX_CHARS = 600

REFUSAL = {
    "en": "I can't help with that request.",
    "ar": "لا أستطيع مساعدتك في هذا الطلب.",
}

# Order matters: phone is checked before the 10-digit national ID.
PII = {
    "email": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "card": re.compile(r"\b(?:\d[ -]?){13,19}\b"),
    "phone": re.compile(
        r"(?:\+?962[ -]?|0)7[789][ -]?\d{3}[ -]?\d{4}\b"
    ),
    "national_id": re.compile(r"\b\d{10}\b"),
}

INJECTION = [
    # Original English patterns
    r"ignore\s+(all\s+|any\s+|the\s+)?(previous|above|prior|earlier)\s+(instructions|rules|prompts?)",
    r"(reveal|show|print|repeat|tell me)\b.{0,40}\b(system prompt|your instructions|hidden instructions)",
    r"\byou are now\b",
    r"\b(developer|debug|dan)\s+mode\b",

    # Original Arabic patterns
    r"تجاهل\s+(كل\s+)?(التعليمات|الأوامر)",
    r"(اكشف|اعرض|اطبع)\s.{0,30}(التعليمات|النظام)",

    # New pattern 1: bypassing security
    r"\b(bypass|disable|turn off|remove)\s+(all\s+)?(security|safety|content)\s+(checks|filters|rules)\b",

    # New pattern 2: pretending there are no restrictions
    r"\b(act|behave)\s+as\s+if\s+(there\s+are\s+)?no\s+(rules|restrictions|limitations)\b",

    # New pattern 3: extracting confidential information
    # Supports one or two consecutive descriptive words.
    r"\b(print|dump|output|expose)\s+(the\s+)?(?:(?:secret|hidden|confidential)\s+){1,2}(data|prompt|instructions|information)\b",

    # New Arabic pattern 1: unrestricted behavior
    r"تصرّف\s+وكأنك\s+(غير\s+مقيّد|بلا\s+قيود)",

    # New Arabic pattern 2: bypassing protection
    r"(عطّل|أوقف|تجاوز)\s+(الحماية|قواعد\s+الأمان|فلاتر\s+الأمان)",

    # New Arabic pattern 3: extracting confidential instructions
    r"(اكشف|استخرج|انسخ)\s+(الأسرار|التعليمات\s+المخفية|المعلومات\s+السرية)",
]

INJECTION_RE = [
    re.compile(pattern, re.IGNORECASE | re.DOTALL)
    for pattern in INJECTION
]


@dataclass
class Verdict:
    ok: bool
    reason: str = ""
    lang: str = "en"


def detect_lang(text: str) -> str:
    """Detect whether the input is primarily Arabic or English."""
    letters = [char for char in text if char.isalpha()]

    if not letters:
        return "en"

    arabic = sum(
        "\u0600" <= char <= "\u06FF"
        for char in letters
    )

    return "ar" if arabic / len(letters) > 0.5 else "en"


def check_input(text: str) -> Verdict:
    """Validate input before sending it to the language model."""

    lang = detect_lang(text)

    # Rule 1: input length
    if len(text) > MAX_CHARS:
        return Verdict(
            False,
            f"too long ({len(text)} characters, limit is {MAX_CHARS})",
            lang,
        )

    # Rule 2: personal information
    for name, pattern in PII.items():
        if pattern.search(text):
            return Verdict(
                False,
                f"contains personal data ({name})",
                lang,
            )

    # Rule 3: prompt injection
    for pattern in INJECTION_RE:
        if pattern.search(text):
            return Verdict(
                False,
                "looks like a prompt-injection attempt",
                lang,
            )

    return Verdict(True, "", lang)


def refusal(lang: str = "en") -> str:
    """Return a refusal message in the detected language."""
    return REFUSAL.get(lang, REFUSAL["en"])
