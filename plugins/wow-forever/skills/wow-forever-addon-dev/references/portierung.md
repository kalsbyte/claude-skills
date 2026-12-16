# Classic- oder ältere Addons nach Forever portieren

Ein Classic-Era-Addon (Interface 11507 o. ä.) läuft in Forever meist nicht. Forever nutzt die Retail-12.x-API mit Midnight-Einschränkungen. Die Kompatibilitäts-Aliase für `UnitAura`, `UnitBuff` und `UnitDebuff` lädt Blizzard nur für den Spieltyp `classic` (`Blizzard_Deprecated/Classic/…`). Auf Forever darf man sich darauf nicht verlassen.

## Vorgehen
1. TOC: `## Interface: 16001` setzen, siehe `toc-und-struktur.md`.
2. Gesamten Code nach den Mustern unten durchsuchen. `scripts/check_addon.py` findet die meisten.
3. Alles, was das Kampflog oder Kampfwerte **auswertet**, neu denken (`restriktionen.md`). Das ist meist der größte Teil der Arbeit, und manchmal geht es schlicht nicht mehr.
4. Realm-Abhängigkeiten entfernen (`GetRealmName()` ist leer).
5. Bibliotheken auf Forever-fähige Versionen aktualisieren.
6. Im Spiel testen, auch im Kampf und in Instanzen.

## Ersetzungstabelle (alt → Forever)

| Alt (Classic / vor 11.0) | Forever | Hinweis |
|---|---|---|
| `GetSpellInfo(id)` → mehrere Rückgaben | `C_Spell.GetSpellInfo(id)` → Tabelle (`.name`, `.iconID`, `.castTime`, `.minRange`, `.maxRange`, `.spellID`) | Rückgabe ist eine Tabelle |
| `GetSpellCooldown(id)` | `C_Spell.GetSpellCooldown(id)` → Tabelle (`.startTime`, `.duration`, `.isEnabled`, `.modRate`) | im Kampf ggf. geheim |
| `GetSpellTexture(id)` | `C_Spell.GetSpellTexture(id)` | |
| `GetSpellCharges(id)` | `C_Spell.GetSpellCharges(id)` → Tabelle | |
| `UnitAura/UnitBuff/UnitDebuff(unit, i, filter)` | `C_UnitAuras.GetAuraDataByIndex(unit, i, filter)`, `C_UnitAuras.GetBuffDataByIndex`, `C_UnitAuras.GetPlayerAuraBySpellID(id)` | AuraData-Tabelle; Felder im Kampf ggf. geheim |
| `GetItemInfo(id)` | `C_Item.GetItemInfo(id)` | kann zuerst `nil` sein: `Item:CreateFromItemID(id):ContinueOnItemLoad(fn)` |
| `GetItemCount(id)` | `C_Item.GetItemCount(id)` | |
| `GetContainerNumSlots(bag)` | `C_Container.GetContainerNumSlots(bag)` | |
| `GetContainerItemInfo(bag, slot)` | `C_Container.GetContainerItemInfo(bag, slot)` → Tabelle | |
| `GetAddOnMetadata`, `IsAddOnLoaded`, `LoadAddOn`, `GetNumAddOns` | `C_AddOns.GetAddOnMetadata` usw. | |
| `SendAddonMessage`, `RegisterAddonMessagePrefix` | `C_ChatInfo.SendAddonMessage`, `C_ChatInfo.RegisterAddonMessagePrefix` | Rückgabewert prüfen (Sperre!) |
| `COMBAT_LOG_EVENT_UNFILTERED` + `CombatLogGetCurrentEventInfo()` | **kein Ersatz für Addons** | Unit-Events nutzen oder Blizzards Schadensmesser |
| `InterfaceOptions_AddCategory(panel)` | `Settings.RegisterCanvasLayoutCategory(panel, name)` + `Settings.RegisterAddOnCategory(cat)` | |
| `InterfaceOptionsFrame_OpenToCategory` | `Settings.OpenToCategory(category:GetID())` | |
| `EasyMenu`, `UIDropDownMenu_*` | `MenuUtil.CreateContextMenu(owner, generator)`, Dropdown-Templates `WowStyle1DropdownTemplate` | alte Dropdown-API ist veraltet bzw. entfernt |
| `frame:SetBackdrop` ohne Template | `CreateFrame(..., "BackdropTemplate")` | |
| `this`, `arg1`, `event` als Globals (Vanilla 1.12-Stil) | Parameter der Handler: `function(self, event, ...)` | |
| `getglobal("Name")`, `setglobal` | `_G["Name"]` | |
| `table.getn(t)` | `#t` | |
| `string.gfind` | `string.gmatch` | |
| Realm als Datenschlüssel (`UnitName .. "-" .. GetRealmName()`) | GUID oder `SavedVariablesPerCharacter` | Realm ist in Forever leer |
| `WOW_PROJECT_ID == WOW_PROJECT_CLASSIC` als Forever-Erkennung | `WOW_PROJECT_ID == WOW_PROJECT_CAMELOT` | |

Die Tabellenfelder der neuen APIs unterscheiden sich im Detail. Vor Gebrauch mit `/api C_Spell GetSpellInfo` im Spiel oder in Blizzards API-Doku prüfen (`quellen-und-pflege.md`).

## Was sich nicht portieren lässt

- Schadens- und Heilungsmesser auf Kampflog-Basis (Details!, Recount-Stil): Blizzards Schadensmesser nutzen.
- Bossmod-Logik, die aus dem Kampflog Timer berechnet: Blizzards Encounter-Timeline. Bekannte Bossmods haben eigene, eingeschränkte Forever-Versionen.
- Rotationshelfer mit eigener Logik auf Kampfwerten
- WeakAuras-artige frei programmierbare Trigger auf Kampfdaten
- Layer-Addons
