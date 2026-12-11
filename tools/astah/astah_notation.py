"""
astah_notation.py — keeps the .asta reference projects in line with the diagrams without opening Astah.

    python tools/astah/astah_notation.py en     <in.asta> <out.asta>   # English-notation copy of a project
    python tools/astah/astah_notation.py report <in.asta>              # names the dictionary does not cover yet
    python tools/astah/astah_notation.py rename <in.asta> <out.asta> <old>=<new> [...]
                                                                        # rename an element everywhere (e.g. a
                                                                        # class renamed in diagrams/specs.py)

It uses AstahNames.java (Astah API, standalone mode) to dump and apply names, and diagrams/notation.py to
translate them, so the slides, the wiki and the .asta files share one dictionary
(diagrams/i18n/notation-en.json). Requires Astah (UML or Professional) installed; set ASTAH_HOME if it is
not in C:\\Program Files\\astah-UML.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'diagrams'))
import notation  # noqa: E402

ASTAH = os.environ.get('ASTAH_HOME', r'C:\Program Files\astah-UML')
CP = os.pathsep.join([os.path.join(ASTAH, 'astah-api.jar'), os.path.join(ASTAH, 'astah-uml.jar'),
                      os.path.join(ASTAH, 'lib', '*')])
JAVA = os.path.join(ASTAH, 'jre', 'bin', 'java.exe' if os.name == 'nt' else 'java')
BUILD = os.path.join(tempfile.gettempdir(), 'isf-astah-tool')


def _compile():
    if os.path.exists(os.path.join(BUILD, 'AstahNames.class')) and \
            os.path.getmtime(os.path.join(BUILD, 'AstahNames.class')) >= os.path.getmtime(os.path.join(HERE, 'AstahNames.java')):
        return
    os.makedirs(BUILD, exist_ok=True)
    subprocess.run(['javac', '--release', '17', '-encoding', 'UTF-8', '-cp', CP, '-d', BUILD,
                    os.path.join(HERE, 'AstahNames.java')], check=True)


def _run(*args):
    _compile()
    r = subprocess.run([JAVA, '-Xshare:off', '-cp', CP + os.pathsep + BUILD, 'AstahNames', *args],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0:
        raise SystemExit(r.stderr[-2000:])
    return r.stdout


def _unclean(s):
    return re.sub(r'\\(.)', lambda m: {'n': '\n', 't': '\t'}.get(m.group(1), m.group(1)), s)


def _clean(s):
    return s.replace('\\', '\\\\').replace('\t', '\\t').replace('\n', '\\n')


def dump(asta):
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, 'names.tsv')
        _run('dump', os.path.abspath(asta), out)
        rows = []
        for line in open(out, encoding='utf-8'):
            ident, kind, name = line.rstrip('\n').split('\t', 2)
            rows.append((ident, kind, _unclean(name)))
        return rows


def translate_name(name):
    return '\n'.join(notation.tr(line) for line in name.split('\n'))


def apply(asta, mapping, out_asta):
    with tempfile.TemporaryDirectory() as tmp:
        m = os.path.join(tmp, 'map.tsv')
        with open(m, 'w', encoding='utf-8', newline='\n') as f:
            for ident, name in mapping.items():
                f.write(ident + '\t' + _clean(name) + '\n')
        return _run('apply', os.path.abspath(asta), m, os.path.abspath(out_asta)).strip()


SPANISH = re.compile(r'\b(de|la|el|los|las|del|que|por|para|con|una|un|su|es|en|y|se)\b|[áéíóúñ]', re.I)


def main(argv):
    cmd = argv[0] if argv else ''
    if cmd == 'en':
        rows = dump(argv[1])
        mapping = {i: translate_name(n) for i, k, n in rows if n and translate_name(n) != n}
        out = apply(argv[1], mapping, argv[2])
        pending = []
        for line in out.splitlines():
            if line.startswith('PENDING\t'):
                _, diagram_id, diagram, targets, x, y, color, text = line.split('\t', 7)
                pending.append({'diagramId': diagram_id, 'diagram': _unclean(diagram), 'anchorTo': targets.split(','),
                                'x': float(x), 'y': float(y), 'color': color, 'text': _unclean(text)})
            else:
                print(line)
        if pending:
            path = os.path.join(tempfile.gettempdir(), os.path.basename(argv[2]) + '.pending.json')
            json.dump(pending, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            print('%d rich-text notes must be recreated inside Astah (agent + Astah Copilot MCP): %s'
                  % (len(pending), path))
    elif cmd == 'report':
        rows = dump(argv[1])
        left = sorted({translate_name(n) for i, k, n in rows if n and SPANISH.search(translate_name(n))})
        print('%d names still look Spanish after translation' % len(left))
        for n in left:
            print('  ', n.replace('\n', ' / '))
    elif cmd == 'rename':
        pairs = dict(a.split('=', 1) for a in argv[3:])
        rows = dump(argv[1])
        mapping = {}
        for i, k, n in rows:
            new = re.sub(r'\b(%s)\b' % '|'.join(map(re.escape, pairs)), lambda m: pairs[m.group(1)], n) if n else n
            if new != n:
                mapping[i] = new
        print(apply(argv[1], mapping, argv[2]))
    else:
        print(__doc__)


if __name__ == '__main__':
    main(sys.argv[1:])
