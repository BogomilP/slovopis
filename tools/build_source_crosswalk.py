#!/usr/bin/env python3
"""Render the selected exact-source bridge as a human-readable offline page."""
from pathlib import Path
from html import escape
import json,sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from source_crosswalk import compile_crosswalk

def run(root=P):
 r=root/'references';record=json.loads((r/'BERON-SOURCE-CROSSWALK.json').read_text(encoding='utf-8'));registry=json.loads((r/'LANGUAGE-COVERAGE.json').read_text(encoding='utf-8'));cards={c['id']:c for c in json.loads((r/'editorial-cards.json').read_text(encoding='utf-8'))}
 rows=compile_crosswalk(record,cards,registry['groups'])
 if registry.get('source_crosswalk')!=rows:raise ValueError('Source crosswalk browser registry differs from canonical mapping.')
 e=lambda s:escape(str(s),quote=True)
 names={'related':'Свързани бележки / Related','partial':'Частична опора / Partial','new_note':'Ново уточнение / New note'}
 contents=[]
 for key,v in rows.items():
  ids=''.join(f'<li><code>{e(i)}</code> · {e(cards[i]["title"])}</li>' for i in v['card_ids'])
  contents.append(f'<article id="ref-{e(key)}"><div class="head"><span class="tag {e(v["status"])}">{e(names[v["status"]])}</span><a href="{e(v["source_url"])}" class="ref">БЕРОН /{e(key)} ↗</a></div><h2>{e(v["topic_bg"])}</h2><p>{e(v["scope_note_bg"])}</p><details><summary>Свързани локални бележки · {len(v["card_ids"])}</summary><ul>{ids}</ul></details></article>')
 sentence=f'{len(rows)} проверени крайни препратки; 3 водят и до новите две авторски бележки, 20 са само навигационни мостове към съществуващи бележки. 18 свързани, 2 частични, 3 с ново уточнение.'
 html='''<!doctype html><html lang="bg"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"><title>Slovopis · Мост към проверен източник</title><style>
:root{color-scheme:light dark;--paper:#faf8f1;--card:#fff;--ink:#183735;--muted:#465c5c;--accent:#006653;--line:#d6cab5;--soft:#eee9d9}@media(prefers-color-scheme:dark){:root{--paper:#151c22;--card:#1b252c;--ink:#e9eeee;--muted:#b7c8ca;--accent:#71d7c2;--line:#435158;--soft:#293b3d}}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.58 system-ui,sans-serif}main{max-width:980px;padding:2rem 1rem;margin:auto}a{color:var(--accent);overflow-wrap:anywhere}h1{font-size:clamp(2rem,4vw,3rem);margin:.4rem 0}h2{font-size:1.2rem;margin:.75rem 0 .4rem}p{max-width:84ch}article{padding:1rem;margin:1rem 0;border:1px solid var(--line);border-radius:.8rem;background:var(--card)}.kicker{color:var(--muted);text-transform:uppercase;letter-spacing:.08em;font-size:.81rem}.warning{border:2px solid var(--accent);border-radius:.8rem;padding:1rem;font-weight:600;background:var(--card)}.head{display:flex;justify-content:space-between;align-items:flex-start;gap:.5rem;flex-wrap:wrap}.tag{font-size:.77rem;padding:.2rem .5rem;border-radius:.4rem;background:var(--soft);border:1px solid var(--line)}.tag.partial{border-style:dashed}.tag.new_note{border-color:var(--accent)}.ref{font-weight:600}details{margin-top:.7rem}summary{cursor:pointer;color:var(--accent)}li{overflow-wrap:anywhere}code{overflow-wrap:anywhere}footer{margin-top:2rem;border-top:1px solid var(--line);padding-top:1rem}
</style></head><body><main><p class="kicker">Slovopis · v%s · Independent source bridge</p><nav><a href="START.html">← Начало / Start</a> · <a href="BERON-COVERAGE.html">Отчет за препратките</a> · <a href="references/BERON-SOURCE-CROSSWALK.json">JSON</a></nav><h1>Проверен източник ↔ локална бележка</h1><p>%s</p><div class="warning">Това не е официалният текст, препис на страницата или доказателство за пълно покритие. Related/Свързани означава релевантна независима бележка, не еквивалент; Partial/Частична означава ограничена опора. New note/Ново уточнение означава нова авторска бележка, не официално правило в оригинал. Мостовете без структурна карта не участват в отделния отчет за цитирани ID.</div><p>За офлайн справка въведи номера или точния HTTPS адрес на източника в режим „Правила“ или „Обхват“ на START.html. Агент: <code>bg_section</code> или <code>bg_coverage</code> с точния номер; получаваш подбрани карти и <code>source_crosswalk</code> с границите на справката. Не използвай самата навигационна връзка за автоматична редакция.</p>%s<footer>Проверено на %s. Клик върху официален източник отваря сайта само по твой избор. Локалната страница не зарежда външни ресурси.</footer></main></body></html>'''%(e(record['edition']),e(sentence),''.join(contents),e(record['checked_date']))
 (root/'SOURCE-CROSSWALK.html').write_text(html,encoding='utf-8')
if __name__=='__main__':run()
