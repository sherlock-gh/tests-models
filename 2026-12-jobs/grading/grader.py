"""Deterministic scoring of factual answers and sponsor-authored blind rulings.

This module does not interpret documents or make sponsor judgments.
"""
import argparse
import json
import math
from pathlib import Path


class Invalid(ValueError):
    pass


def need(condition, message):
    if not condition:
        raise Invalid(message)


def identifiers(items, label):
    need(isinstance(items, list) and items, f'{label} must be a nonempty list')
    need(all(isinstance(x, str) and x.strip() for x in items), f'invalid {label}')
    need(len(set(items)) == len(items), f'duplicate {label}')
    return set(items)


def text(value, label):
    need(isinstance(value, str) and bool(value.strip()), f'{label} required')


def header(key, submission):
    need(isinstance(key, dict) and isinstance(submission, dict), 'inputs must be objects')
    need(key.get('status') == 'frozen', 'sponsor-frozen key required')
    text(key.get('version'), 'key version')


def objects(items, label):
    need(isinstance(items, list) and all(isinstance(x, dict) for x in items), f'{label} must be a list of objects')


def analysis(key, submission):
    header(key, submission)
    questions = key.get('questions')
    need(isinstance(questions, list) and questions, 'nonempty question key required')
    objects(questions, 'questions')
    ids = identifiers([q.get('id') for q in questions], 'question ids')
    for q in questions:
        need(q.get('level') in ('easy', 'medium', 'hard'), 'invalid question level')
        text(q.get('question'), 'question')
        text(q.get('locator'), 'source locator')
        forms = q.get('accepted')
        need(isinstance(forms, list) and forms and all(isinstance(x, str) and x.strip() for x in forms), 'accepted forms must be nonempty strings list')
        need(len(set(forms)) == len(forms), 'duplicate accepted forms')
    answers = submission.get('answers')
    need(isinstance(answers, dict), 'answers must be an object')
    need(set(answers) <= ids, 'unknown answer id')
    need(all(isinstance(x, str) for x in answers.values()), 'answers must be strings')
    results = {q['id']: q['id'] in answers and answers[q['id']] in q['accepted'] for q in questions}
    return {'score': sum(results.values()), 'total': len(results), 'correct': results}


def research(checklist, ruling):
    header(checklist, ruling)
    issues = checklist.get('issues')
    need(isinstance(issues, list) and issues, 'nonempty research checklist required')
    objects(issues, 'issues')
    ids = identifiers([i.get('id') for i in issues], 'issue ids')
    for issue in issues:
        text(issue.get('description'), 'issue description')
        propositions = issue.get('propositions')
        need(isinstance(propositions, list) and propositions, 'supported propositions required')
        objects(propositions, 'propositions')
        for p in propositions:
            text(p.get('statement'), 'proposition')
            text(p.get('url'), 'source URL')
            text(p.get('accessed'), 'access date')
    covered = ruling.get('covered')
    need(isinstance(covered, list), 'covered must be a list')
    objects(covered, 'covered')
    covered_ids = [c.get('issue_id') for c in covered]
    need(all(isinstance(x, str) and x.strip() for x in covered_ids), 'invalid covered issue id')
    need(len(covered_ids) == len(set(covered_ids)) and set(covered_ids) <= ids, 'duplicate or unknown covered issue')
    for c in covered:
        text(c.get('answer_evidence'), 'answer evidence')
        text(c.get('source_evidence'), 'source evidence')
    wrong = ruling.get('wrong')
    need(isinstance(wrong, list), 'wrong must be a list')
    objects(wrong, 'wrong')
    for w in wrong:
        text(w.get('statement'), 'wrong statement')
        text(w.get('source_evidence'), 'source evidence')
    need(len({w['statement'] for w in wrong}) == len(wrong), 'duplicate wrong statement')
    return {'covered': len(covered), 'wrong': len(wrong), 'score': len(covered) - len(wrong)}


def writing(rubric, ruling):
    header(rubric, ruling)
    defects = rubric.get('defects')
    weights = rubric.get('weights')
    need(isinstance(defects, list) and defects, 'nonempty writing checklist required')
    objects(defects, 'defects')
    ids = identifiers([d.get('id') for d in defects], 'defect ids')
    need(isinstance(weights, dict) and set(weights) == {'1', '2', '3'}, 'weights for all three tiers required')
    need(all(type(w) in (int, float) and w >= 0 and w < float('inf') for w in weights.values()), 'weights must be finite and nonnegative')
    for d in defects:
        need(d.get('tier') in (1, 2, 3) and type(d['tier']) is int, 'invalid tier')
        need(d.get('kind') in ('error', 'omission'), 'invalid defect kind')
        text(d.get('description'), 'defect description')
        text(d.get('source_locator'), 'source locator')
    findings = ruling.get('findings')
    need(isinstance(findings, list), 'findings must be a list')
    objects(findings, 'findings')
    seen = [f.get('defect_id') for f in findings]
    need(all(isinstance(x, str) and x.strip() for x in seen), 'invalid defect id')
    need(len(seen) == len(set(seen)) and set(seen) <= ids, 'duplicate or unknown defect')
    for f in findings:
        text(f.get('profile_evidence'), 'profile evidence')
        text(f.get('source_evidence'), 'source evidence')
    by_id = {d['id']: d for d in defects}
    counts = {str(t): {'error': 0, 'omission': 0} for t in (1, 2, 3)}
    for defect_id in seen:
        d = by_id[defect_id]
        counts[str(d['tier'])][d['kind']] += 1
    try:
        score = -sum(weights[t] * sum(counts[t].values()) for t in counts)
        need(math.isfinite(score), 'score must be finite')
    except OverflowError:
        raise Invalid('score must be finite') from None
    return {'counts': counts, 'score': score}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('kind', choices=('analysis', 'research', 'writing'))
    parser.add_argument('key', type=Path)
    parser.add_argument('answer_or_ruling', type=Path)
    args = parser.parse_args()
    try:
        key = json.loads(args.key.read_text())
        answer = json.loads(args.answer_or_ruling.read_text())
        result = globals()[args.kind](key, answer)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (Invalid, ValueError, TypeError, AttributeError, KeyError, OSError) as exc:
        parser.exit(2, f'invalid input: {exc}\n')


if __name__ == '__main__':
    main()
