---
name: update
description: Pravidelná aktualizace rozpisu Matchday (index.html) - odstraní staré zápasy, porovná kompletní rozpis (u Barçy všechny soutěže včetně pohárů a přáteláků) s webem, zapíše změny a nové zápasy, ověří stránku a commitne + pushne. Spouští uživatel ručně přes /update.
disable-model-invocation: true
---

# /update - aktualizace rozpisu Matchday

Projekt: `/Users/premek/Code/Match Calendar` (statické `index.html`, GitHub Pages, remote `origin/main`).
Stránka sleduje FC Barcelonu, Real Madrid, Arsenal (+ záložka Národní). Časy jsou **pražské** (CET/CEST).
Uživatel vyvolání `/update` bere jako zadání celého postupu včetně **commitu a pushe na main** na konci.

## Postup

1. **Dnešek:** `date "+%Y-%m-%d %H:%M"`. Stránka skrývá zápasy starší než 10 dní, takže zápasy s datem před (dnes - 10 dní) se odstraňují.
2. **Barça - kompletní kontrola (povinná při každém updatu):** uživatel chce na stránce **všechny zápasy A-týmu mužů Barçy**: La Liga, UCL, Copa del Rey, Supercopa, přáteláky (Gamper, turné, zápasy během sezóny) i cokoli dalšího (Superpohár UEFA, Interkontinentální pohár, MS klubů).
   - Projdi **celý** oficiální rozpis do konce sezóny, nejen nejbližší týdny: https://www.fcbarcelona.com/en/football/first-team/schedule (a čerstvé klubové články typu "calendario del mes").
   - Porovnej oběma směry: každý zápas ze zdroje má kartu se správným datem a časem; každá `fcb` karta je pořád ve zdroji. Zápas se může přesunout i o měsíce (např. ligové kolo předehrané z února na prosinec kvůli Supercopě).
   - Rozpis na webu klubu nemusí obsahovat vše: zvlášť vyhledej pohár a Supercopu (termíny kol a losů, RFEF) a přáteláky ("Barça amistoso <měsíc rok>", "Barcelona friendly <month year>").
   - Pro Supercopu věř RFEF (rozpis klubu může semifinále označit jako "Final").
3. **Co zbývá:** vypiš zbylé zápasy (`data-date`, `data-teams`, `data-when`, `data-comp-label`) a vyber ty, které je potřeba ověřit (platí hlavně pro Real a Arsenal):
   - všechny s `čas TBA` v horizontu cca 3-4 týdnů (La Liga potvrzuje čas 15-20 dní předem, PL TV výběry po dávkách cca 6 týdnů předem),
   - všechny ostatní zápasy v nejbližších ~6 týdnech (mohly se přesunout o den, např. na sobotu/neděli/pondělí kvůli TV),
   - ligová kola přesunutá na jiný měsíc (účastníci Supercopy, odložené zápasy),
   - poháry Realu a Arsenalu: chybějící zápasy nabídni v závěru, ale nepřidávej bez pokynu,
   - u záložky Národní: pokud je prázdná, nabídni doplnění nejbližšího reprezentačního okna (Liga národů ČR/Francie/Španělsko), ale nepřidávej bez pokynu.
4. **Ověření na webu** (WebSearch, případně WebFetch). Hledej zprávy typu "El X-Y se jugará el ... a las ..." (realmadrid.com, infobae, eldesmarque), "LaLiga horarios jornada N", "Premier League fixture amendments", arsenal.com novinky, UEFA seznam zápasů pro UCL (jen 3 zápasy v 18:45, ostatní 21:00).
   - **Převod času:** Španělsko, Francie, Itálie atd. = stejné jako Praha. **UK čas + 1 h = Praha** (celoročně, DST se mění ve stejný den).
   - `laliga.com/en-GB` ukazuje UTC (o 2 h méně než Praha v létě), nespoléhat na něj.
   - Shrnutí z WebSearch/WebFetch bývají nespolehlivá (špatná data, vymyšlené detaily). Každou změnu ověř **alespoň ve dvou nezávislých zdrojích**, preferuj oficiální oznámení klubu/ligy. Při rozporu nebo nejistotě zápas **neměň** (nech TBA) a uveď to v závěru.
   - Zapisuj jen změny, které opravdu platí; nic nehádej. Neudělané/nejisté body vypiš uživateli.
5. **Zápis:** vytvoř JSON a spusť skript (cesta relativně k projektu):
   ```bash
   python3 "/Users/premek/Code/Match Calendar/.claude/skills/update/update.py" /cesta/updates.json --dry-run   # nejdřív nanečisto
   python3 "/Users/premek/Code/Match Calendar/.claude/skills/update/update.py" /cesta/updates.json
   ```
   JSON (dočasný soubor patří do scratchpadu, ne do repa):
   ```json
   {"updates": [
     {"teams": "Arsenal – Brentford", "date": "2027-01-06", "new": "2027-01-05T20:30:00"},
     {"teams": "Real Madrid – Celta", "date": "2026-11-22", "tba": true}
   ],
   "remove": [
     {"teams": "Barça — 1/16 finále, soupeř po losu", "date": "2026-12-16"}
   ],
   "add": [
     {"team": "fcb", "comp": "cup", "label": "Copa del Rey", "date": "2026-12-16T21:00:00",
      "home": "<domácí>", "away": "FC Barcelona", "home_key": "<ZKR>", "away_key": "fcb"},
     {"team": "fcb", "comp": "friendly", "label": "Přátelák", "date": "2027-07-25T00:00:00", "tba": true,
      "title": "Barça — přátelák, soupeř bude upřesněn"}
   ]}
   ```
   `teams` = přesný text `data-teams` (s pomlčkou "–"), `date` = **aktuální** datum karty v souboru. Skript: smaže staré zápasy, přepíše `data-date`/`data-when`/`mc-day`/`mc-date`/`mc-time`, přeřadí karty do správných měsíčních sekcí a seřadí je, odstraní prázdné měsíce a nastaví razítko "Aktualizováno" (`#updatedPill`) na aktuální čas. Při neshodě `teams`/`date` skončí chybou.
   Karty (i pro reprezentace) přidávej přes `add`, ne ručně:
   - `comp`: `laliga`, `epl`, `chl` (filtr Liga), `friendly` (Přátelské), `draw` (Losy), `cup` (Copa, Supercopa a další poháry; jen filtr Vše), `nations`.
   - `team`: `fcb`, `rm`, `ars`, `nat`, nebo víc čárkou (`fcb,rm` pro sdílené losy a finále).
   - Dva týmy: `home`, `away`, `home_key`, `away_key` (`fcb`/`rm`/`ars` malými, soupeři zkratkou velkými, národní `CZE`/`FRA`/`SPA`; `SPA`, ne `ESP`, to je Espanyol). Chybějící logo `img/<zkratka>.png` skript ohlásí; doplň ho přes `download_logos.py` (přidej zkratku do `ARTICLES`).
   - Bez dvou týmů (los, neznámý soupeř, finále): jen `title`.
   - **Poháry:** potvrzený termín kola přidej hned, i bez soupeře (`title` "… soupeř po losu"), spolu s kartou losu. Po losu starou kartu `remove` a přidej zápas se soupeři. Zápas podmíněný postupem přidej, až když je potvrzený; výjimka je finále Supercopy (jen pár dní po semifinále), které má neutrální kartu "Finále Supercopy — vítězové semifinále" a po semifinále se nahradí nebo odstraní.
   - Uprav poznámku "Zatím chybí v přehledu" (`.note`) v `index.html`, pokud už neodpovídá.
6. **Kontrola:**
   - počty `<article>`/`</article>`, `<section>`/`</section>`, `<div>`/`</div>` sedí,
   - karty jsou chronologicky, dny v týdnu sedí s datem (dělá skript),
   - stránka: otevři `index.html` v prohlížeči (`mcp__Claude_Browser__navigate` na `file://...`; relativní obrázky se tam nenačtou, to je normální, pro obrázky použij `preview_start` s dočasným `launch.json` na `python3 -m http.server`, po testu smaž) a přes `javascript_tool` ověř: počty karet pro Vše/Barça/Real/Arsenal/Národní, text banneru `#usText` ("Rozpis je aktuální" vs. "Doporučená aktualizace"), nejbližší zápas.
   - Zavři záložky prohlížeče, ukonči servery, nenechávej v repu dočasné soubory.
7. **Commit + push:** `git add index.html` (a jen nové soubory, které patří k změně), commit česky/anglicky stručně "co a proč" (styl předchozích commitů: např. "Prune past fixtures and refresh kickoff times and dates"), připoj trailer `Co-Authored-By` podle aktuálního system-reminderu, `git push origin main`.
8. **Závěr uživateli (stručně, česky, bez výsledků a bez zmínek o postupu či vyřazení - stránka je spoiler-free):** hash commitu; co se přidalo a odebralo; které termíny/časy se změnily; které zápasy zůstávají TBA nebo nejisté a proč; zda je záložka Národní prázdná; stav banneru.

## Pravidla stránky, na která pozor

- Banner "Doporučená aktualizace" se zobrazí, když je zápas (i los) do 14 dnů bez potvrzeného času (`čas TBA`). Cíl updatu je dostat banner na zelenou; pokud čas ještě není vyhlášený, nech TBA.
- Razítko "Aktualizováno" je statický text, skript ho přepisuje; při ruční úpravě bez skriptu ho přepiš ručně.
- Neodstraňuj záložky ani nepřidávej funkce; update se týká jen dat zápasů.
