#!/usr/bin/env python3
"""Every kind in webtools/ is well formed, and the sizing rule in README.md gives sane sheets for 8, 24 and 60 people.

    python3 webtools/_tests/test_kinds.py
"""
import json, math, os, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROBLEMS = []

def load(name):
    with open(os.path.join(HERE, name)) as f:
        return json.load(f)

def check(cond, msg):
    if not cond:
        PROBLEMS.append(msg)

def hm(s):
    h, m = s.split(':')
    return int(h) * 60 + int(m)

def sized(kind, people=None, date='2027-01-09', start=None, end=None, count=4):
    """The README rule. Dates are left as day offsets; times as minutes after midnight."""
    out = []
    shifts = kind.get('shifts')
    for s in kind['slots']:
        if 'from' in s and (people is None or people < s['from']):
            continue
        need = s['need'] if 'need' in s else (min(s['max'], max(s['min'], math.ceil(people / s['per']))) if people else s['min'])
        if kind.get('everyDays'):
            for i in range(count):
                out.append({'label': s['label'], 'need': need, 'day': i * kind['everyDays']})
        elif shifts and start and end and s.get('at'):
            a, b = hm(start), hm(end)
            if s['at'] == 'shift':
                t = a
                while t < b:
                    out.append({'label': s['label'], 'need': need, 'start': t, 'end': min(b, t + shifts['shiftMinutes'])})
                    t += shifts['shiftMinutes']
            elif s['at'] == 'setup' and shifts.get('setupMinutes'):
                out.append({'label': s['label'], 'need': need, 'start': a - shifts['setupMinutes'], 'end': a})
            elif s['at'] == 'cleanup' and shifts.get('cleanupMinutes'):
                out.append({'label': s['label'], 'need': need, 'start': b, 'end': b + shifts['cleanupMinutes']})
        else:
            out.append({'label': s['label'], 'need': need, **({'day': 0} if date else {})})
    return out

signup = load('signup-kinds.json')
STORED = {'potluck', 'volunteer', 'snacks', 'carpool', 'other'}
for key, k in signup['kinds'].items():
    where = 'signup ' + key
    check(k.get('kind') in STORED, where + ': kind must be one the server stores')
    check(k.get('name') and k.get('title') and k.get('words'), where + ': needs name, title and words')
    check(len(k.get('title', '')) <= 100, where + ': title over 100')
    for s in k['slots']:
        check(len(s['label']) <= 80, where + ': label over 80: ' + s['label'])
        check(('need' in s) != ('per' in s), where + ': a slot has need OR per: ' + s['label'])
        if 'per' in s:
            check(1 <= s['min'] <= s['max'] <= 99, where + ': min/max out of 1-99: ' + s['label'])
        else:
            check(1 <= s['need'] <= 99, where + ': need out of 1-99: ' + s['label'])
        check(s.get('at') in (None, 'shift', 'setup', 'cleanup'), where + ': unknown at')
        if s.get('at'):
            check(bool(k.get('shifts')), where + ': at without shifts')
    for people in (8, 24, 60):
        sheet = sized(k, people, start='10:00', end='16:00', count=4)
        check(1 <= len(sheet) <= 100, where + ' for %d: %d slots' % (people, len(sheet)))
        check(all(1 <= s['need'] <= 99 for s in sheet), where + ' for %d: a need out of range' % people)
        total = sum(s['need'] for s in sheet)
        check(total <= max(people * 8, 40), where + ' for %d: %d places is too many' % (people, total))
    check(len(sized(k)) >= 1, where + ': no slots without a head count')

# The potluck the guide promises: more mains for more people, Plates only from 10.
p8, p24, p60 = (sized(signup['kinds']['potluck'], n) for n in (8, 24, 60))
mains = lambda s: next(x['need'] for x in s if x['label'] == 'Main dish')
check(mains(p8) == 2 and mains(p24) == 3 and mains(p60) == 8, 'potluck mains for 8/24/60: %d %d %d' % (mains(p8), mains(p24), mains(p60)))
check(not any(x['label'].startswith('Plates') for x in p8), 'potluck for 8 has no Plates slot')
check(all(x.get('day') == 0 for x in p24), 'a potluck given a day carries it on every slot (the page shows when)')
check(not any('day' in x for x in sized(signup['kinds']['potluck'], 24, date=None)), 'no day given, none invented')
check(any(x['label'].startswith('Plates') for x in p24), 'potluck for 24 has a Plates slot')
vol = sized(signup['kinds']['volunteer'], 40, start='10:00', end='16:00')
check([x['label'] for x in vol].count('Front table') == 3, 'volunteer 10-16 makes three two-hour shifts')
check(vol[0]['label'] == 'Setup' and vol[0]['start'] == 9 * 60, 'setup starts an hour before')

STORED_POLL = {'meal', 'meeting', 'practice', 'class', 'trip', 'game', 'party', 'other'}
for name in ('invite-kinds.json', 'poll-kinds.json'):
    for key, k in load(name)['kinds'].items():
        check(k.get('kind') in STORED_POLL, name + ' ' + key + ': kind must be one Plan stores')
        check(isinstance(k.get('minutes'), int) and 15 <= k['minutes'] <= 720, name + ' ' + key + ': minutes 15-720')
        check(k.get('words'), name + ' ' + key + ': needs words')
for key, k in load('split-kinds.json')['kinds'].items():
    check(k.get('costs') and all(len(c) <= 80 for c in k['costs']), 'split ' + key + ': costs')

if PROBLEMS:
    print('FAIL\n- ' + '\n- '.join(PROBLEMS))
    sys.exit(1)
print('PASS: %d sign-up kinds, %d invite kinds, %d poll kinds, %d split kinds' % (
    len(signup['kinds']), len(load('invite-kinds.json')['kinds']), len(load('poll-kinds.json')['kinds']), len(load('split-kinds.json')['kinds'])))
