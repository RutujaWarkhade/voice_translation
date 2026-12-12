"""
translator.py - PART 2 of the translation layer  (Member 2)
===========================================================
This file is the BRAIN of translation. It does not call any website
itself; it uses the services from translation_services.py (Member 1).

    - LANGUAGES        : the languages VoiceBridge supports
    - fallback chain   : try each service in order until one works
    - cache            : the same sentence is never translated twice
    - rate limit       : at most 2 translations at the same time
    - translate()      : the async function main.py calls

main.py uses:      LANGUAGES  and  translate()
contacts.py uses:  LANGUAGES
"""

import asyncio
from functools import lru_cache

from translation_services import SERVICES   # <- Member 1's file

LANGUAGES = {
    "en": {"name": "English",          "locale": "en-IN"},
    "hi": {"name": "हिन्दी (Hindi)",    "locale": "hi-IN"},
    "mr": {"name": "मराठी (Marathi)",   "locale": "mr-IN"},
}

# Allow only 2 translations at the same time.
_translation_limit = asyncio.Semaphore(2)


@lru_cache(maxsize=2048)
def _translate_sync(text: str, src: str, tgt: str) -> str:
    """Try each service in order and return the first good result."""
    errors = []
    for service in SERVICES:
        try:
            translated = service(text, src, tgt)
            if translated and translated.strip():
                return translated
        except Exception as error:
            errors.append(f"{service.__name__}: {str(error)[:80]}")
            print("translator failed ->", errors[-1])
    raise RuntimeError("; ".join(errors) or "all services returned empty text")


async def translate(text: str, src: str, tgt: str) -> str:
    """Translate text from src to tgt. Returns "" if all services failed."""
    if not text.strip() or src == tgt:
        return text
    async with _translation_limit:
        try:
            return await asyncio.to_thread(_translate_sync, text, src, tgt)
        except Exception as error:
            print("ALL translators failed:", str(error)[:200])
            return ""
