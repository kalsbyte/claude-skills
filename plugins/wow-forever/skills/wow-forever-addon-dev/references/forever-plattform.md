# WoW Forever als Addon-Plattform

Datenstand: 16.12.2026. Primärquelle ist Blizzards UI-Code, Zweig `forever` (1.60.1.71427), verglichen mit Zweig `live` (Retail 12.1.7.71423). Community-Angaben sind als solche markiert.

## Der Client

| Punkt | Forever | Quelle |
|---|---|---|
| Client-Basis | Moderner Retail-Client (Midnight-Architektur), **nicht** der Classic-Era-Client | Blizzard-Vertreter im WoW-UI-Discord, laut Icy Veins: „shares Mainline WoW's UI architecture, including the vast majority of APIs available in 12.1.5“; UI-Code bestätigt |
| Interner Name | **Camelot** | `Blizzard_ProjectConstants/Camelot/ProjectConstants.lua` |
| Projekt-ID | `WOW_PROJECT_ID == WOW_PROJECT_CAMELOT` (= 18) | dito. Zum Vergleich: `WOW_PROJECT_MAINLINE = 1`, `WOW_PROJECT_CLASSIC = 2` |
| Spielversion | 1.60.1 | `version.txt` im Forever-Zweig |
| TOC-Interface | **16001** (1.60.1 ohne Punkte) | Community, übereinstimmend auf mehreren Seiten und passend zum Versionsschema. Im Spiel mit `/dump (select(4, GetBuildInfo()))` prüfen |
| Ordner | `World of Warcraft\_forever_\Interface\AddOns\` und `…\_forever_\WTF\` | Community-Installationsanleitungen. Ältere Beta-Ordner hießen `_classic_beta_` |
| Lade-Flag in Blizzard-TOCs | `[AllowLoadGameType camelot]` | Blizzard-TOCs, z. B. `Blizzard_ActionBar.toc` |

### Forever im Code erkennen

```lua
local IS_FOREVER = WOW_PROJECT_CAMELOT ~= nil and WOW_PROJECT_ID == WOW_PROJECT_CAMELOT
```

Prüfe nicht auf `WOW_PROJECT_ID == WOW_PROJECT_CLASSIC`. Das ist in Forever falsch, obwohl das Spiel nach Classic aussieht.

## Unterschiede zu Retail (12.1.x)

Die API-Dokumentation beider Zweige ist fast identisch. In Forever **fehlen** nur diese Retail-Systeme:

- UI-Addons: `Blizzard_CenterReticle`, `Blizzard_FrameVisibilityUtils`, `Blizzard_GameModeInfoDisplay`, `Blizzard_GamepadInfoHUD`, `Blizzard_PersonalGrowingResourceDisplay`, `Blizzard_ScribeUI`, `Blizzard_SpellTypeIconOverlay`, `Blizzard_WoWHack*`
- API-Dokus: `GameModeExpBarUI`, `InstanceRunSaveMgrConstants`, `LegacySystem`, `MawBuffs`, `ScribeUI`, `WoWHackAppearance`, `WoWHackCharacterStats`

Forever hat etwa 216 eigene Override-Dateien in `Camelot/`-Unterordnern, z. B. Aktionsleiste, Chat, Edit Mode, Schadensmesser, Charaktererstellung und Klassenliste. Dazu kommt ein eigener Gruppenfinder im Vanilla-Stil (`Blizzard_GroupFinder_VanillaStyle`). Wer Blizzard-Frames umbaut (Skins, Hooks), muss deshalb den **Forever-Code** ansehen, nicht den Retail-Code.

Inhaltlich ist die Spielwelt Classic-artig. Viele Retail-APIs existieren zwar, liefern aber leere oder irrelevante Daten (Garnisonen, Covenants, Delves, Housing usw.). Baue darauf keine Funktionen auf.

Die Klassenliste (`CLASS_SORT_ORDER` im Forever-Override) enthält nur die neun Vanilla-Klassen: Krieger, Paladin, Priester, Schamane, Druide, Schurke, Magier, Hexenmeister, Jäger.

## Unterschiede zu Classic Era / Season of Discovery / Anniversary

- Andere API-Generation: Classic-Addons brauchen einen eigenen Forever-Build. Siehe `portierung.md`.
- Die Midnight-Einschränkungen (Secret Values, Kampflog-Sperre, Addon-Nachrichten-Sperre) gibt es in Classic nicht, in Forever schon.
- Edit Mode, das moderne Einstellungsmenü (`Settings`-API), der Addon-Kompartment-Button an der Minikarte, der eingebaute Schadensmesser (`C_DamageMeter`) und der Cooldown-Manager (`C_CooldownViewer`) sind vorhanden.

## Forever-spezifische Eingriffe von Blizzard

### Realm-Informationen sind leer (seit Hotfix um den 20.11.2026)

`GetRealmName()` gibt `""` zurück und `GetRealmID()` gibt `0` zurück. Die Realm-Teile von `C_BattleNet`-Spielkontodaten sind ebenfalls leer. Blizzard will damit gezielte Layer-Addons abschalten, darunter Layer Swap und TitanLayer. Quelle: Wowhead-News sowie Issues und PRs von Addon-Autoren. Das genaue Datum nennen die Quellen unterschiedlich.

Konsequenzen für eigenen Code:

- Verwende Realm-Namen **nie** als Schlüssel für SavedVariables. Nutze `UnitGUID("player")` oder `UnitName("player")` plus Klasse. Pro-Charakter-Daten gehören einfach in `SavedVariablesPerCharacter`.
- Zieh den Realm nicht aus GUIDs oder anderen Feldern heraus. Blizzard behandelt das als Umgehung, und es kann jederzeit wegfallen.
- Bau nichts, was Layer erkennt oder wechselt.

### Kampf-Addons

Die Forever-Entwickler wollen Anpassung durch Addons erhalten. Addons sollen aber nicht „too much power and control over a player's experience“ bekommen (laut Game Informer, zitiert von Icy Veins). Umgehungen behandelt Blizzard laut Berichten von Fall zu Fall per Hotfix. Rechne also damit, dass Grauzonen-Code plötzlich bricht.

## Was zuverlässig funktioniert

Unkritisch und gut geeignet für eigene Addons:

- Anzeige-Addons: eigene Frames, Leisten, Texte, Tooltips erweitern, Minikarten- und Kompartment-Buttons
- Komfort außerhalb des Kampfes: Taschen, Post, Händler (Reparieren, Grauzeug verkaufen), Quest-Helfer, Notizen, Erinnerungen
- Chat-Erweiterungen (außer während einer Chat-Sperre, siehe `restriktionen.md`)
- Charakter-, Beruf- und Inventarübersichten mit SavedVariables
- Anzeigen, die Secret Values nur an Widgets weiterreichen (Lebensbalken, Texte), ohne sie selbst auszuwerten
