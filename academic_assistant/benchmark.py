"""Benchmark: Academic Weapon vs. plain chat on the same Claude model.

Run on the Mac that holds the API key (same data folder as the app):
    python3 -m academic_assistant.benchmark benchmarks/pe_finance.json

Conditions (same model, same questions):
  plain_no_files   - a student asks a chatbot cold (no course files)
  plain_all_files  - every saved file for the class pasted into one prompt
                     (the "upload everything to ChatGPT" baseline)
  academic_weapon  - this app: retrieval + quote-checked citations
Scoring is keyword-based against an answer key written from the syllabus,
lecture decks and Brightspace calendar; review the saved answers by hand too.
Writes answers privately under the app data directory and prints a markdown table.
"""
import json
import re
import sys
import time
from datetime import date
from pathlib import Path

from . import materials, providers, tutor
from .profile import load_secrets, data_directory

PLAIN_SYSTEM = 'You are a helpful assistant for a university student. Answer the question directly and concisely.'


def _plain(question, context=None):
    content = question if context is None else (
        'Here are my course files:\n\n' + context + '\n\nQuestion: ' + question)
    payload_system = PLAIN_SYSTEM
    providers.LAST_USAGE = None
    client = providers.assignments.Anthropic(api_key=__import__('os').environ['ANTHROPIC_API_KEY'])
    model = __import__('os').environ.get('ANTHROPIC_MODEL', providers.assignments.MODEL)
    msg = client.messages.create(model=model, max_tokens=1500, system=payload_system,
                                 messages=[{'role': 'user', 'content': content}])
    usage = providers._record_usage('claude', getattr(msg, 'model', model), getattr(msg, 'usage', None))
    return ''.join(getattr(b, 'text', '') for b in msg.content), usage, 0


def _app(course, question):
    providers.LAST_USAGE = None
    r = tutor.chat(course, question, consent=True)
    cites = sum(len(b.get('evidence') or []) for b in r.get('blocks') or [])
    return r.get('text') or '', r.get('usage'), cites


def score(item, text):
    if not any(item.get(k) for k in ('all','any','none_regex')):return False
    low = text.lower()
    ok = all(k.lower() in low for k in item.get('all', []))
    if item.get('any'):
        ok = ok and any(k.lower() in low for k in item['any'])
    if item.get('none_regex') and re.search(item['none_regex'], low):
        ok = False
    return ok


def class_context(course):
    docs = [m for m in materials.library()['materials'] if m['course_id'] == course]
    parts = []
    for m in docs:
        full = materials.get_material(m['id'])
        parts.append('=== ' + m['title'] + ' ===\n' + full['text'])
    return '\n\n'.join(parts)


def run(spec_path, conditions=('plain_no_files', 'plain_all_files', 'academic_weapon')):
    load_secrets()
    spec = json.loads(Path(spec_path).read_text())
    if spec.get('privacy_redacted'):raise ValueError('This public benchmark index is redacted. Supply your private evaluation specification instead.')
    course = next(c for c in materials.library()['courses'] if c['name'] == spec['class_name'])['id']
    context = class_context(course)
    rows = []
    for item in spec['questions']:
        for cond in conditions:
            start = time.time()
            try:
                if cond == 'plain_no_files':
                    text, usage, cites = _plain(item['question'])
                elif cond == 'plain_all_files':
                    text, usage, cites = _plain(item['question'], context)
                else:
                    text, usage, cites = _app(course, item['question'])
                error = None
            except Exception as exc:  # record, never stop the whole run
                text, usage, cites, error = '', None, 0, type(exc).__name__
            rows.append({'id': item['id'], 'type': item['type'], 'condition': cond, 'correct': bool(text) and score(item, text),
                         'citations': cites, 'seconds': round(time.time() - start, 1),
                         'cost_usd': (usage or {}).get('cost_usd'), 'input_tokens': (usage or {}).get('input_tokens'),
                         'error': error, 'answer': text})
            print(item['id'], cond, 'OK' if rows[-1]['correct'] else 'miss', flush=True)
    folder = data_directory() / 'benchmarks'
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    out = folder / ('results-' + date.today().isoformat() + '-' + __import__('uuid').uuid4().hex[:8] + '.json')
    fd = __import__('os').open(out, __import__('os').O_WRONLY | __import__('os').O_CREAT | __import__('os').O_EXCL, 0o600)
    with __import__('os').fdopen(fd, 'w') as saved:
        saved.write(json.dumps({'spec': Path(spec_path).name, 'context_chars': len(context), 'rows': rows}, indent=2))
    print('\n' + summary(rows))
    print('\nSaved', out)
    return rows


def summary(rows):
    lines = ['| Condition | Correct | Unanswerable handled | With verifiable citation | Avg cost / question | Avg seconds |',
             '|---|---|---|---|---|---|']
    for cond in dict.fromkeys(r['condition'] for r in rows):
        rs = [r for r in rows if r['condition'] == cond]
        un = [r for r in rs if r['type'] == 'unanswerable']
        costs = [r['cost_usd'] for r in rs if r['cost_usd'] is not None]
        lines.append('| %s | %d/%d | %d/%d | %d/%d | %s | %.1f |' % (
            cond, sum(r['correct'] for r in rs), len(rs), sum(r['correct'] for r in un), len(un),
            sum(r['citations'] > 0 for r in rs), len(rs),
            ('$%.4f' % (sum(costs) / len(costs))) if costs else 'n/a', sum(r['seconds'] for r in rs) / len(rs)))
    return '\n'.join(lines)


if __name__ == '__main__':
    run(sys.argv[1] if len(sys.argv) > 1 else 'benchmarks/pe_finance.json')
