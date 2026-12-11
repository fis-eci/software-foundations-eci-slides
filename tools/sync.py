"""
sync.py — one command after editing a diagram (diagrams/specs.py) or the notation dictionary
(diagrams/i18n/notation-en.json). It keeps the three copies of every diagram in line:

  1. slides  · diagrams/specs.py writes diagrams/out (Spanish) and diagrams/out/en (English notation)
             · build_presentations.py inlines them into the slides and rebuilds the decks
  2. wiki    · loads the same SVG files from the slides site ({{ site.diagrams_url }}), so there is nothing to
               copy: it only checks that every diagram the wiki references exists
  3. .asta   · regenerates the English-notation copies (<name>-EN.asta) of the reference Astah projects when
               the Spanish project or the dictionary changed (tools/astah/astah_notation.py, Astah API)

    python tools/sync.py                 # all of it
    python tools/sync.py --no-asta       # skip the Astah step (no Astah installed)
    python tools/sync.py --wiki <path>   # wiki checkout (default: ../software-foundations-eci)

Rich-text notes (L,P,A notes of the sequence diagrams) are recreated in place by the Astah step; if Astah refuses
any of them, the step prints a JSON file to hand to an agent with the Astah Copilot MCP server
(see .claude/skills/sync-diagrams/SKILL.md). Commit and push both repositories afterwards.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DICT = os.path.join(ROOT, 'diagrams', 'i18n', 'notation-en.json')
STAMP = os.path.join(ROOT, 'tools', 'astah', 'stamp.json')


def run(*cmd):
    print('$', ' '.join(os.path.relpath(c, ROOT) if os.path.isabs(c) else c for c in cmd), flush=True)
    r = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True, encoding='utf-8',
                       errors='replace')
    out = '\n'.join(l for l in (r.stdout + r.stderr).splitlines() if ' INFO ' not in l and not l.startswith('INFO'))
    if r.returncode:
        sys.exit(out[-3000:])
    return out.strip()


def digest(*paths):
    h = hashlib.sha256()
    for p in paths:
        h.update(open(p, 'rb').read())
    return h.hexdigest()


def check_wiki(wiki):
    used = set()
    for md in glob.glob(os.path.join(wiki, '*.md')):
        used |= set(re.findall(r'\{\{ site\.diagrams_url \}\}/en/([\w-]+\.svg)', open(md, encoding='utf-8').read()))
    missing = [n for n in sorted(used) if not os.path.exists(os.path.join(ROOT, 'diagrams', 'out', 'en', n))
               or not os.path.exists(os.path.join(ROOT, 'diagrams', 'out', n))]
    print('wiki: %d diagrams referenced, %d missing %s' % (len(used), len(missing), missing or ''))
    return not missing


def sync_asta(wiki):
    stamps = json.load(open(STAMP, encoding='utf-8')) if os.path.exists(STAMP) else {}
    pending = []
    for src in sorted(glob.glob(os.path.join(wiki, 'assets', 'astah', '*.asta'))):
        if src.endswith('-EN.asta'):
            continue
        name = os.path.basename(src)
        dst = src[:-5] + '-EN.asta'
        key = digest(src, DICT)
        if stamps.get(name) == key and os.path.exists(dst):
            print('asta: %s is up to date' % os.path.basename(dst))
            continue
        out = run(os.path.join('tools', 'astah', 'astah_notation.py'), 'en', src, dst)
        print(out)
        m = re.search(r'Astah Copilot MCP\): (.+\.json)', out)
        if m:
            pending.append(m.group(1))
        stamps[name] = key
        report = run(os.path.join('tools', 'astah', 'astah_notation.py'), 'report', dst)
        print(report)
    json.dump(stamps, open(STAMP, 'w', encoding='utf-8'), indent=1)
    return pending


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--wiki', default=os.path.join(os.path.dirname(ROOT), 'software-foundations-eci'))
    ap.add_argument('--no-asta', action='store_true')
    a = ap.parse_args()
    print(run(os.path.join('diagrams', 'specs.py')))
    built = run('build_presentations.py').splitlines()
    print(next((l for l in built if 'built successfully' in l), built[-1]))
    ok = check_wiki(a.wiki) if os.path.isdir(a.wiki) else print('wiki: not found at', a.wiki)
    pending = [] if a.no_asta else sync_asta(a.wiki)
    print()
    if pending:
        print('NEXT: %d .asta file(s) have rich-text notes to recreate inside Astah. Open Astah and ask the agent:'
              % len(pending))
        for p in pending:
            print('   "/sync-diagrams recreate the notes listed in %s"' % p)
    print('Then review and commit both repositories (slides: diagrams/out, decks; wiki: assets/astah).')
    if ok is False:
        sys.exit(1)


if __name__ == '__main__':
    main()
