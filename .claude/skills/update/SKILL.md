---
name: update
description: Pravidelná aktualizace rozpisu Matchday (index.html) - odstraní staré zápasy, porovná kompletní rozpis Barçy, Realu Madrid a Coma 1907 (všechny soutěže včetně pohárů a přáteláků) s webem, zapíše změny a nové zápasy, ověří stránku a commitne + pushne. Spouští uživatel ručně přes /update.
disable-model-invocation: true
---

# /update - aktualizace rozpisu Matchday

Projekt: `/Users/premek/Code/Match Calendar` (statické `index.html`, GitHub Pages, remote `origin/main`).
Stránka sleduje FC Barcelonu, Real Madrid a Como 1907 (+ záložka Národní). Arsenal uživatele nezajímá; v rozpisu je jen jako soupeř sledovaných klubů. Časy jsou **pražské** (CET/CEST).
Uživatel vyvolání `/update` bere jako zadání celého postupu včetně **commitu a pushe na main** na konci.

## Postup

1. **Dnešek:** `date "+%Y-%m-%d %H:%M"`. Stránka skrývá zápasy starší než 10 dní, takže zápasy s datem před (dnes - 10 dní) se odstraňují.
2. **Kompletní kontrola všech tří klubů (povinná při každém updatu):** uživatel chce na stránce **všechny zápasy A-týmu mužů Barçy, Realu Madrid a Coma**: liga, UCL, domácí pohár a superpohár, přáteláky (Gamper, turné, zápasy během sezóny) i cokoli dalšího (Superpohár UEFA, Interkontinentální pohár, MS klubů).
   - Projdi **celý** rozpis do konce sezóny, nejen nejbližší týdny:
     - Barça: https://www.fcbarcelona.com/en/football/first-team/schedule (a čerstvé klubové články typu "calendario del mes"),
     - Real: realmadrid.com (články "se jugará el ... a las ...", "los partidos de <měsíc>"),
     - Como: https://it.wikipedia.org/wiki/Como_1907_2026-2027 (v další sezóně odpovídající stránka), https://vavel.it/data/como-1907/calendario/ a oznámení "anticipi e posticipi Serie A" (DAZN, Corriere dello Sport, Calcio e Finanza); comofootball.com se strojově nenačte.
   - Porovnej oběma směry: každý zápas ze zdroje má kartu se správným datem a časem; každá karta sledovaného klubu je pořád ve zdroji. Zápas se může přesunout i o měsíce (např. ligové kolo předehrané z února na prosinec kvůli Supercopě).
   - Rozpis nemusí obsahovat vše: zvlášť vyhledej poháry (Copa del Rey a Supercopa u RFEF, Coppa Italia: termíny kol a losů) a přáteláky ("<klub> amistoso / amichevole / friendly <měsíc rok>").
   - Pro Supercopu věř RFEF (rozpis klubu může semifinále označit jako "Final").
3. **Co ověřit přednostně:** vypiš zbylé zápasy (`data-date`, `data-teams`, `data-when`, `data-comp-label`):
   - všechny s `čas TBA` v horizontu cca 3-4 týdnů (La Liga potvrzuje čas 15-20 dní předem, Serie A vyhlašuje časy po blocích několika kol),
   - všechny ostatní zápasy v nejbližších ~6 týdnech (mohly se přesunout o den kvůli TV),
   - zápasy Serie A bez času vedeme na nedělní datum kola s `čas TBA`; po vyhlášení přepiš den i čas,
   - u záložky Národní: pokud je prázdná, nabídni doplnění nejbližšího reprezentačního okna (Liga národů ČR/Francie/Španělsko), ale nepřidávej bez pokynu.
4. **Ověření na webu** (WebSearch, případně WebFetch). Hledej zprávy typu "El X-Y se jugará el ... a las ..." (realmadrid.com, infobae, eldesmarque), "LaLiga horarios jornada N", "Serie A anticipi e posticipi", UEFA seznam zápasů pro UCL (jen 3 zápasy v 18:45, ostatní 21:00).
   - **Převod času:** Španělsko, Itálie, Francie atd. = stejné jako Praha. **UK čas + 1 h = Praha** (celoročně, DST se mění ve stejný den).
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
     {"teams": "Atalanta – Como 1907", "date": "2027-01-06", "new": "2027-01-06T20:45:00"},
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
   - `comp`: `laliga`, `seriea`, `chl` (filtr Liga), `friendly` (Přátelské), `draw` (Losy), `cup` (Copa, Supercopa, Coppa Italia a další poháry; jen filtr Vše), `nations`.
   - `team`: `fcb`, `rm`, `com`, `nat`, nebo víc čárkou (`fcb,rm` pro sdílené losy a finále, `fcb,com` pro vzájemný zápas).
   - Dva týmy: `home`, `away`, `home_key`, `away_key` (`fcb`/`rm`/`com` malými, soupeři zkratkou velkými, národní `CZE`/`FRA`/`SPA`; `SPA`, ne `ESP`, to je Espanyol). Chybějící logo `img/<zkratka>.png` skript ohlásí; doplň ho přes `download_logos.py` (přidej zkratku do `ARTICLES`).
   - Bez dvou týmů (los, neznámý soupeř, finále): jen `title`.
   - `draw` (`RRRR-MM-DD`): den losu u karty, která na něj čeká (neznámý soupeř nebo čas). Banner ji do konce toho dne ignoruje. Pokud den losu ještě není vyhlášený, dej den, kdy končí předchozí kolo (dřív se losovat nemůže). Datum losu ověř ve dvou zdrojích.
   - **Poháry:** potvrzený termín kola přidej hned, i bez soupeře (`title` "… soupeř po losu"), spolu s kartou losu. Po losu starou kartu `remove` a přidej zápas se soupeři. Zápas podmíněný postupem přidej, až když je potvrzený; výjimka je finále Supercopy (jen pár dní po semifinále), které má neutrální kartu "Finále Supercopy — vítězové semifinále" a po semifinále se nahradí nebo odstraní.
   - Uprav poznámku "Zatím chybí v přehledu" (`.note`) v `index.html`, pokud už neodpovídá.
6. **Kontrola:**
   - počty `<article>`/`</article>`, `<section>`/`</section>`, `<div>`/`</div>` sedí,
   - karty jsou chronologicky, dny v týdnu sedí s datem (dělá skript),
   - stránka: otevři `index.html` v prohlížeči (`mcp__Claude_Browser__navigate` na `file://...`; relativní obrázky se tam nenačtou, to je normální, pro obrázky použij `preview_start` s dočasným `launch.json` na `python3 -m http.server`, po testu smaž) a přes `javascript_tool` ověř: počty karet pro Vše/Barça/Real/Como/Národní, text banneru `#usText` ("Rozpis je aktuální" vs. "Doporučená aktualizace"), nejbližší zápas.
   - Zavři záložky prohlížeče, ukonči servery, nenechávej v repu dočasné soubory.
7. **Commit + push:** `git add index.html` (a jen nové soubory, které patří k změně), commit česky/anglicky stručně "co a proč" (styl předchozích commitů: např. "Prune past fixtures and refresh kickoff times and dates"), připoj trailer `Co-Authored-By` podle aktuálního system-reminderu, `git push origin main`.
8. **Závěr uživateli (stručně, česky, bez výsledků a bez zmínek o postupu či vyřazení - stránka je spoiler-free):** hash commitu; co se přidalo a odebralo; které termíny/časy se změnily; které zápasy zůstávají TBA nebo nejisté a proč; zda je záložka Národní prázdná; stav banneru.

## Pravidla stránky, na která pozor

- Banner "Doporučená aktualizace" se zobrazí, když je zápas do 14 dnů bez potvrzeného času (`čas TBA`). Před losem se nezobrazuje: nepočítají se karty losů ani karty s `data-draw`, jehož den ještě neuplynul. Cíl updatu je dostat banner na zelenou; pokud čas ještě není vyhlášený, nech TBA.
- Razítko "Aktualizováno" je statický text, skript ho přepisuje; při ruční úpravě bez skriptu ho přepiš ručně.
- Neodstraňuj záložky ani nepřidávej funkce; update se týká jen dat zápasů.
