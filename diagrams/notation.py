"""
notation.py — Spanish → English notation for diagrams and code (identifiers only; prose stays in Spanish).

One dictionary (i18n/notation-en.json) drives every copy of a diagram:
  * diagrams/specs.py --lang en   → SVG with English notation (boxes re-measured with the English text)
  * design-system/eci-slides.js   → code blocks of the slides, at run time
  * wiki _includes/eci-notation.html → code blocks of the wiki, at run time
  * tools/astah/AstahNotation.java → element names inside the .asta projects

Lookup order: phrases (whole string) > identifiers (exact token) > words (parts of camelCase, snake_case and
UPPER_SNAKE identifiers). Text between double quotes is data and is never translated.
"""
import html
import json
import os
import re

_D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'i18n', 'notation-en.json'),
                    encoding='utf-8'))
PHRASES, IDS, WORDS = _D['phrases'], _D['identifiers'], _D['words']
_NORM = {re.sub(r'\s+', ' ', k): v for k, v in PHRASES.items()}   # phrases match regardless of spacing
TOKEN = re.compile(r'[A-Za-zÁÉÍÓÚÜÑáéíóúüñ_][A-Za-z0-9ÁÉÍÓÚÜÑáéíóúüñ_]*')
CAMEL = re.compile(r'(?<=[a-záéíóúñ0-9])(?=[A-ZÁÉÍÓÚÑ])')


def _case(src, dst):
    if src.isupper():
        return dst.upper()
    if src[:1].isupper():
        return dst[:1].upper() + dst[1:]
    return dst


def token(t):
    """Translate one identifier."""
    if t in IDS:
        return IDS[t]
    if '_' in t.strip('_'):                                   # snake_case / UPPER_SNAKE
        parts = t.split('_')
        out = [(_case(p, IDS.get(p) or WORDS.get(p.lower(), p)) if p else p) for p in parts]
        return '_'.join(out) if out != parts else t
    parts = CAMEL.split(t)
    if len(parts) > 1:                                        # camelCase / PascalCase
        out = [_case(p, IDS.get(p) or WORDS.get(p.lower(), p)) for p in parts]
        if out != parts:
            first = out[0]
            out[0] = first[:1].lower() + first[1:] if t[:1].islower() else first[:1].upper() + first[1:]
            return ''.join(out)
    return t


def tr(text):
    """Translate a display string: a whole phrase, or identifier by identifier outside quotes."""
    if not text or not text.strip():
        return text
    key = text.strip()
    if key in PHRASES:
        return text.replace(key, PHRASES[key])
    norm = re.sub(r'\s+', ' ', key)
    if norm in _NORM:
        return text.replace(key, _NORM[norm])
    pieces = re.split(r'("[^"]*")', text)
    return ''.join(p if p.startswith('"') else TOKEN.sub(lambda m: token(m.group(0)), p) for p in pieces)


def tr_svg(markup):
    """Translate the text nodes of an SVG fragment (<text> and <tspan> content)."""
    def repl(m):
        return m.group(1) + html.escape(tr(html.unescape(m.group(2))), quote=False)
    return re.sub(r'(<(?:text|tspan)\b[^>]*>|</tspan>)([^<]+)(?=<)', repl, markup)
