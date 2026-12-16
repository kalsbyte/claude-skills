---
name: wow-forever-addon-dev
description: 'Addons für WoW Forever (World of Warcraft: Forever, „Classic Plus“, interner Name Camelot) schreiben, portieren, debuggen und prüfen – Lua, XML, TOC-Datei, SavedVariables, Einstellungsmenü, Slash-Befehle. Kennt die Besonderheiten des Forever-Clients (Retail-12.x-API mit Midnight-Einschränkungen statt Classic-API, Interface 16001, Ordner _forever_, Secret Values, gesperrtes Kampflog, leere Realm-Namen). Unbedingt verwenden, sobald jemand ein WoW-Addon, ein Lua-Skript für WoW, eine .toc-Datei, eine WeakAura-Alternative, ein Classic-Addon-Port oder einen Lua-Fehler aus WoW erwähnt – auch wenn „Forever“ nicht ausdrücklich fällt, der Nutzer aber WoW Forever spielt.'
---

# WoW-Forever-Addon-Entwicklung

WoW Forever sieht aus wie Classic, läuft aber auf dem **modernen Retail-Client**. Blizzards eigener UI-Code für Forever (Zweig `forever`, Version 1.60.1) ist bis auf wenige Retail-Systeme identisch mit Retail 12.1.x und hat Projekt-ID `WOW_PROJECT_CAMELOT = 18`. Daraus folgen die drei wichtigsten Regeln:

1. **Retail-API verwenden, nicht Classic-API.** Classic-Era-Addons und Classic-Tutorials (`GetSpellInfo()` global, `UnitBuff`, `CombatLogGetCurrentEventInfo`, `this`/`arg1`) funktionieren nicht. Es gilt die Namespace-API (`C_Spell`, `C_Item`, `C_AddOns`, `C_UnitAuras`, `C_ChatInfo` …).
2. **Midnight-Einschränkungen gelten voll.** Kampfdaten kommen als *Secret Values*: Das Addon darf sie anzeigen, aber nicht auswerten. `COMBAT_LOG_EVENT_UNFILTERED` ist für Addons gesperrt. Details und Muster stehen in `references/restriktionen.md`.
3. **Was Blizzard nicht will, nicht bauen.** Keine Automatisierung von Kampfentscheidungen, kein „Welchen Knopf drücke ich jetzt“-Rechner auf Basis geheimer Werte, keine Umgehung von Secret Values oder Layer-Erkennung. Das bricht ohnehin beim nächsten Hotfix und verstößt gegen Blizzards erklärte Linie.

Dein Wissen über WoW-Addons stammt größtenteils aus Classic- und Pre-Midnight-Zeit und ist hier oft **falsch**. Lies vor dem Schreiben von Code die passende Referenzdatei. Wenn eine Funktion nicht dort steht, prüfe sie gegen Blizzards Quellcode (siehe `references/quellen-und-pflege.md`), statt sie aus dem Gedächtnis zu nehmen.

## Welche Datei wofür

| Thema | Datei |
|---|---|
| Was an Forever anders ist als an Retail und Classic (Client, Interface, Ordner, Realm, fehlende Systeme) | `references/forever-plattform.md` |
| Secret Values, Kampflog, Addon-Nachrichten, Kampfsperre und Taint, was Blizzard erlaubt | `references/restriktionen.md` |
| TOC-Format, Ordnerstruktur, SavedVariables, Einstellungsmenü, Lokalisierung | `references/toc-und-struktur.md` |
| Saubere Code-Muster, Performance, Debuggen, Testen, Veröffentlichen | `references/best-practices.md` |
| Classic- oder ältere Retail-Addons nach Forever portieren (Ersetzungstabelle) | `references/portierung.md` |
| Quellen, Datenstand, API selbst nachprüfen | `references/quellen-und-pflege.md` |

## Ablauf beim Schreiben eines Addons

1. **Ziel klären**, falls unklar: was das Addon anzeigen oder tun soll, ob es im Kampf oder in Instanzen funktionieren muss und ob es Daten speichern soll. Liegt die Idee in einem gesperrten Bereich (Kampflog auswerten, Bossmechaniken berechnen, Gegner automatisch markieren, Layer finden), sag das direkt. Schlag dann eine erlaubte Alternative vor, etwa nur anzeigen statt rechnen oder Blizzards eingebauten Schadensmesser bzw. Cooldown-Manager nutzen.
2. **Vom Template starten**: `assets/template/MeinAddon/` kopieren und umbenennen. Ordnername, TOC-Dateiname und Addon-Name müssen übereinstimmen.
3. **Code schreiben** nach `references/best-practices.md`: privater Namespace über `local addonName, ns = ...`, keine Globals außer SavedVariables und Slash-Variablen, ereignisgesteuert statt `OnUpdate`-Polling.
4. **Jede API-Funktion gegenprüfen**: Steht sie in den Referenzen? Gibt sie im Kampf Secret Values zurück (`SecretReturns`)? Falls du unsicher bist, schau in Blizzards API-Doku für den Forever-Zweig.
5. **Statisch prüfen**: `python3 scripts/check_addon.py <Addon-Ordner>`. Das Skript findet typische Forever-Fehler: falsche Interface-Nummer, fehlende Dateien, Classic-APIs, Kampflog-Registrierung, Realm-Abhängigkeit und versehentliche Globals. Es ersetzt keinen Test im Spiel.
6. **Ausliefern**: den vollständigen Addon-Ordner mit Installationshinweis (`World of Warcraft\_forever_\Interface\AddOns\<Name>\`) und kurzer Testanleitung im Spiel (`/reload`, Lua-Fehler einschalten, siehe `best-practices.md`).

## Antwortstil

Deutsch, knapp, praxisnah. Code-Kommentare kurz, auf Deutsch oder Englisch, wie der Nutzer es bevorzugt. Liefere immer vollständige, lauffähige Dateien statt Fragmenten. Sag ehrlich, welche Teile du nur statisch geprüft hast. Im Spiel testen kann nur der Nutzer, und Hotfixes ändern die API laufend.
