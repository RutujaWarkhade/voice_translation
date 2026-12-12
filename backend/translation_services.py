"""
translation_services.py - PART 1 of the translation layer  (Member 1)
=====================================================================
This file only TALKS TO the outside translation services.
Each function takes (text, src, tgt) and returns the translated text,
or raises an error if that service fails.

    1. google_gtx()   - Google Translate's public web address (direct call)
    2. google_deep()  - Google Translate through deep_translator
    3. mymemory()     - MyMemory through deep_translator

translator.py (Member 2) imports SERVICES from here and decides
which one to use, in which order.
"""

import json
import os
import urllib.parse
import urllib.request

from dotenv import load_dotenv

load_dotenv()

# MyMemory uses its own language codes.
MYMEMORY_CODES = {"en": "en-GB", "hi": "hi-IN", "mr": "mr-IN"}

# Optional: an email raises MyMemory's free daily limit (set it in .env).
MYMEMORY_EMAIL = os.getenv("MYMEMORY_EMAIL")

# Seconds to wait for a service before giving up.
TIMEOUT = 8


def google_gtx(text: str, src: str, tgt: str) -> str:
    """Service 1: Google Translate's public web address."""
    url = "https://translate.googleapis.com/translate_a/single?" + urllib.parse.urlencode({
        "client": "gtx", "sl": src, "tl": tgt, "dt": "t", "q": text,
    })
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        data = json.loads(response.read().decode("utf-8"))
    return "".join(piece[0] for piece in data[0] if piece[0])


def google_deep(text: str, src: str, tgt: str) -> str:
    """Service 2: Google Translate through deep_translator."""
    from deep_translator import GoogleTranslator
    return GoogleTranslator(source=src, target=tgt).translate(text)


def mymemory(text: str, src: str, tgt: str) -> str:
    """Service 3: MyMemory through deep_translator."""
    from deep_translator import MyMemoryTranslator
    extra_options = {"email": MYMEMORY_EMAIL} if MYMEMORY_EMAIL else {}
    translator = MyMemoryTranslator(
        source=MYMEMORY_CODES[src], target=MYMEMORY_CODES[tgt], **extra_options,
    )
    return translator.translate(text)


# The order in which translator.py tries the services.
SERVICES = (google_gtx, google_deep, mymemory)
