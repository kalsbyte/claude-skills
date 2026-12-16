# Logitech G502 – Tastenbelegung für WoW Forever

## Tasten der G502 (HERO / Lightspeed; X-Modelle ähnlich)

| Taste | Lage | Hinweis |
|---|---|---|
| Links / Rechts | Haupttasten | in WoW für Zielen/Kamera lassen |
| Mitteltaste | Mausrad drücken | WoW erkennt sie direkt (Button3) |
| Rad links / rechts | Rad kippen | über G HUB auf Tastenkombination legen |
| G4 / G5 | Daumen hinten / vorne | WoW erkennt sie direkt (Button4/5) |
| G6 | Daumen vorne unten („Sniper“) | über G HUB belegen; eignet sich als **G-Shift** |
| G7 / G8 | links neben Linksklick | standardmäßig DPI – in G HUB umbelegen |
| G9 | hinter dem Rad | Radmodus; besser so lassen |

Vorgehen: In G HUB ein eigenes Profil für WoW anlegen. Tasten, die WoW nicht direkt erkennt, auf **ungenutzte Tastenkombinationen** legen (z. B. Strg+Alt+F1 …) und diese im Spiel unter Tastaturbelegung zuweisen. Optional G6 als G-Shift: dann hat jede Taste eine zweite Ebene.

## Mouseover-Makros (Heiler)

Grundform – heilt das Ziel unter der Maus, sonst das aktuelle Ziel bzw. dich:
```
#showtooltip
/cast [@mouseover,help,nodead][help,nodead][@player] Blitzheilung
```
Für Bannen:
```
#showtooltip
/cast [@mouseover,help,nodead][] Magiebannung
```
Hinweis: Mouseover-Bedingungen funktionieren in den modernen Classic-Clients; falls in Forever etwas nicht greift, im Spiel testen.

## Vorschlag: Heilig-/Disziplin-Priesterin (Ausgangspunkt)

| Taste | Belegung | Grund |
|---|---|---|
| G5 (Daumen vorne) | Blitzheilung (Mouseover) | schnellste Spot-Heilung, am häufigsten gebraucht |
| G4 (Daumen hinten) | Erneuerung (Mouseover) | Dauerheilung auf viele Ziele |
| G6 | Machtwort: Schild (Mouseover) – oder G-Shift | Notfall/Tank |
| Mitteltaste | Gebet der Besserung bzw. Sühne (Mouseover) | CD-Zauber, gezielt |
| Rad links | Magiebannung (Mouseover) | Bannen ohne Zielwechsel |
| Rad rechts | Krankheit aufheben (Mouseover) | dito |
| G7 | Große Heilung / Heilen (Mouseover) | effiziente große Heilung |
| G8 | Gebet der Heilung | Gruppenheilung, kein Ziel nötig |
| G-Shift + G5 | Innerer Fokus + Große Heilung (Makro) | Notfall-Burst |
| G-Shift + G4 | Elunes Licht | Krit-Fenster, mit großen Heilungen kombinieren |
| G-Shift + G6 | Verblassen | Bedrohung abbauen |

Tastatur statt Maus: Buffs, Furchtzauberschutz, Psychischer Schrei, Schattenmimik, Elunes Anmut.

## Vorschlag: Gebrechen-Hexenmeister (Ausgangspunkt)

| Taste | Belegung | Grund |
|---|---|---|
| G5 | Verderbnis (Mouseover, harm) | Mehrfach-DoTten ohne Zielwechsel |
| G4 | Omen der Pein (Mouseover, harm) | dito |
| G6 | Fluch (z. B. Fluch der Elemente/Schwäche, Mouseover) | dito |
| Mitteltaste | Furcht (Mouseover) | Kontrolle eines zweiten Gegners |
| Rad links | Todesmantel | Notfall-Heilung + Furcht |
| Rad rechts | Schreckensgeheul | Flächenfurcht |
| G7 | Lebensentzug (Mouseover) | weiterer DoT |
| G8 | Aderlass | Mana |

DoT-Makro:
```
#showtooltip
/cast [@mouseover,harm,nodead][] Verderbnis
```

Diese Belegungen sind Vorschläge; im Gespräch an Spielweise, Modell und Gewohnheiten anpassen.
