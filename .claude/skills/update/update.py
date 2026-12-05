#!/usr/bin/env python3
"""Prune old fixtures, apply date/time changes, re-sort month sections, bump the stamp.

Usage: update.py updates.json [--file PATH] [--dry-run]

updates.json:
{
  "prune_days": 10,                       # optional, default 10 (matches page's display window)
  "updates": [
    {"teams": "Atalanta – Como 1907", "date": "2027-01-06",  # teams text + CURRENT data-date day
     "new": "2027-01-06T20:45:00"},                          # new local (Czech) datetime
    {"teams": "Real Madrid – Celta", "date": "2026-11-22", "tba": true}   # time unknown again
  ],
  "remove": [                             # optional: cancelled matches, outdated placeholders
    {"teams": "Finále Supercopy de España", "date": "2027-02-06"}
  ],
  "add": [                                # optional: new cards
    {"team": "fcb", "comp": "cup", "label": "Supercopa", "date": "2027-02-02T20:00:00",
     "home": "FC Barcelona", "away": "Atlético de Madrid", "home_key": "fcb", "away_key": "ATM"},
    {"team": "fcb,rm", "comp": "draw", "label": "Los Copa", "date": "2026-12-11T00:00:00", "tba": true,
     "title": "Los Copa del Rey – 1/16 finále"},   # "title" = card without two teams
    {"team": "fcb", "comp": "cup", "label": "Copa del Rey", "date": "2027-01-06T00:00:00", "tba": true,
     "title": "Barça — osmifinále, soupeř po losu",
     "draw": "2026-12-18"}                          # draw day: no banner warning until it has passed
  ]
}
"""
import os, re, sys, json, html, datetime

args = sys.argv[1:]
dry = '--dry-run' in args
path = '/Users/premek/Code/Match Calendar/index.html'
if '--file' in args:
    path = args[args.index('--file') + 1]
cfg_path = [a for a in args if not a.startswith('--') and a != path][0]
cfg = json.load(open(cfg_path, encoding='utf-8'))

DAYS = ['Po', 'Út', 'St', 'Čt', 'Pá', 'So', 'Ne']
MONTHS = {1: 'Leden', 2: 'Únor', 3: 'Březen', 4: 'Duben', 5: 'Květen', 6: 'Červen', 7: 'Červenec',
          8: 'Srpen', 9: 'Září', 10: 'Říjen', 11: 'Listopad', 12: 'Prosinec'}

now = datetime.datetime.now()
cutoff = (now - datetime.timedelta(days=cfg.get('prune_days', 10))).strftime('%Y-%m-%d') + 'T00:00:00'

d = open(path, encoding='utf-8').read()
head = '<main class="schedule" id="scheduleRoot">\n'
start = d.index(head) + len(head)
end = d.index('    <div class="empty-state" id="emptyState"')
arts = re.findall(r'      <article class="match-card.*?\n      </article>\n', d[start:end], flags=re.S)


def setdt(a, iso, tba=False):
    dt = datetime.datetime.fromisoformat(iso)
    day = DAYS[dt.weekday()]
    shown = '--:--' if tba else dt.strftime('%H:%M')
    when = '%s %s · %s' % (day, dt.strftime('%d.%m.%Y'), 'čas TBA' if tba else shown)
    a = re.sub(r'data-date="[^"]+"', 'data-date="%s"' % iso, a, count=1)
    a = re.sub(r'data-when="[^"]+"', 'data-when="%s"' % when, a, count=1)
    a = re.sub(r'<span class="mc-day">[^<]*</span>', '<span class="mc-day">%s</span>' % day, a, count=1)
    a = re.sub(r'<span class="mc-date">[^<]*</span>', '<span class="mc-date">%s</span>' % dt.strftime('%d.%m'), a, count=1)
    a = re.sub(r'<span class="mc-time">[^<]*</span>', '<span class="mc-time">%s</span>' % shown, a, count=1)
    return a


TRACKED = {'fcb', 'rm', 'com', 'CZE', 'FRA', 'SPA'}


def side(name, key):
    src = 'img/%s.png' % key.lower()
    if not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(path)), src)):
        print('  WARNING missing logo', src)
    if key in ('fcb', 'rm', 'com'):
        fallback = ('<svg class="badge-svg" style="display:none" viewBox="0 0 40 48" aria-hidden="true">'
                    '<use href="#badge-%s"/></svg>' % key)
    else:
        fallback = '<span class="chip-badge" style="display:none" aria-hidden="true">%s</span>' % key
    return ('<div class="mc-team"><span class="badge-wrap"><img class="team-logo" src="%s" alt="" loading="lazy" '
            'onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'\'">%s</span>'
            '<span class="%s">%s</span></div>'
            % (src, fallback, 'name tracked' if key in TRACKED else 'name', html.escape(name)))


def newcard(c):
    e = html.escape
    accent = 'shared' if ',' in c['team'] else c['team']
    if 'title' in c:
        teams, extra = c['title'], ''
        body = '<div class="mc-special">%s</div>' % e(c['title'])
    else:
        teams = '%s – %s' % (c['home'], c['away'])
        extra = ' data-home="%s" data-away="%s" data-home-key="%s" data-away-key="%s"' % (
            e(c['home']), e(c['away']), c['home_key'], c['away_key'])
        body = '<div class="mc-teams">%s%s</div>' % (side(c['home'], c['home_key']), side(c['away'], c['away_key']))
    a = ('      <article class="match-card t-%s" data-team="%s" data-competition="%s" data-date="%s" '
         'data-teams="%s" data-when="-" data-comp-label="%s"%s>\n'
         '        %s\n'
         '        <div class="mc-meta">\n'
         '          <span class="mc-day"></span>\n'
         '          <span class="mc-date"></span>\n'
         '          <span class="mc-time"></span>\n'
         '          <span class="comp-chip comp-%s">%s</span>\n'
         '        </div>\n'
         '      </article>\n') % (accent, c['team'], c['comp'], c['date'], e(teams), e(c['label']), extra,
                                   body, c['comp'], e(c['label']))
    if c.get('draw'):
        datetime.date.fromisoformat(c['draw'])
        a = a.replace(' data-comp-label=', ' data-draw="%s" data-comp-label=' % c['draw'], 1)
    return setdt(a, c['date'], tba=c.get('tba', False))


upd = {(u['teams'], u['date']): u for u in cfg.get('updates', [])}
drop = {(u['teams'], u['date']) for u in cfg.get('remove', [])}
used, dropped, kept, removed = set(), set(), [], []
for i, a in enumerate(arts):
    date = re.search(r'data-date="([^"]+)"', a).group(1)
    teams = re.search(r'data-teams="([^"]+)"', a).group(1)
    if date < cutoff:
        removed.append((date, teams)); continue
    key = (teams, date[:10])
    if key in drop:
        dropped.add(key); removed.append((date, teams)); continue
    if key in upd:
        u = upd[key]
        if u.get('tba'):
            date = date[:10] + 'T00:00:00'
            a = setdt(a, date, tba=True)
        else:
            date = u['new']
            a = setdt(a, date)
        used.add(key)
    kept.append((date, i, a))

missing = (set(upd) - used) | (drop - dropped)
if missing:
    sys.exit('NO MATCH for updates/remove (check teams text / old date; removed matches cannot be updated): %s' % sorted(missing))

added = cfg.get('add', [])
for n, c in enumerate(added):
    a = newcard(c)
    teams = re.search(r'data-teams="([^"]+)"', a).group(1)
    if any('data-teams="%s"' % teams in k and d_[:10] == c['date'][:10] for d_, _, k in kept):
        sys.exit('DUPLICATE add, card already exists: %s %s' % (teams, c['date'][:10]))
    kept.append((c['date'], len(arts) + n, a))

kept.sort(key=lambda t: (t[0], t[1]))
groups = {}
for date, i, a in kept:
    groups.setdefault(date[:7], []).append(a)
out = ''
for ym in sorted(groups):
    y, m = ym.split('-')
    out += '    <section class="month-group" data-month="%s">\n      <div class="month-header"><span>%s %s</span></div>\n' % (ym, MONTHS[int(m)], y)
    out += ''.join(groups[ym]) + '    </section>\n'
d = d[:start] + out + d[end:]

stamp = now.strftime('%Y-%m-%dT%H:%M:00')
d = re.sub(r'data-updated="[^"]+"', 'data-updated="%s"' % stamp, d, count=1)
d = re.sub(r'<span>Aktualizováno [^<]*</span>',
           '<span>Aktualizováno %s · %s</span>' % (now.strftime('%d.%m.%Y'), now.strftime('%H:%M')), d, count=1)

assert d.count('<article') == d.count('</article>') == len(kept)
assert d.count('<section') == d.count('</section>')

print('cutoff %s: removed %d, kept %d, updates applied %d, added %d' % (cutoff[:10], len(removed), len(kept), len(used), len(added)))
for r in removed: print('  removed', r[0][:10], r[1])
horizon = (now + datetime.timedelta(days=14)).strftime('%Y-%m-%dT%H:%M:%S')


def awaits_draw(a):   # same rule as the page banner
    m = re.search(r'data-draw="([^"]+)"', a)
    return 'data-competition="draw"' in a or bool(m and now.strftime('%Y-%m-%d') <= m.group(1))


stale = [a for dt_, i, a in kept
         if now.strftime('%Y-%m-%dT%H:%M:%S') <= dt_ <= horizon and 'čas TBA' in a and not awaits_draw(a)]
print('TBA within 14 days (banner will warn): %d' % len(stale))
for a in stale: print('  ', re.search(r'data-when="([^"]+)"', a).group(1), re.search(r'data-teams="([^"]+)"', a).group(1))
if dry:
    print('dry-run: file not written')
else:
    open(path, 'w', encoding='utf-8').write(d)
    print('written', path)
