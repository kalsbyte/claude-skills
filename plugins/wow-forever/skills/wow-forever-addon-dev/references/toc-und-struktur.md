# TOC-Datei, Ordnerstruktur, SavedVariables, Einstellungen

## Ordnerstruktur

```
World of Warcraft\_forever_\Interface\AddOns\
└── MeinAddon\                 ← Ordnername == TOC-Name == Addon-Name
    ├── MeinAddon.toc
    ├── Locales\deDE.lua      ← optional
    ├── Locales\enUS.lua
    ├── Core.lua
    ├── Options.lua
    └── Libs\                  ← eingebettete Bibliotheken, optional
```

Häufigster Installationsfehler: doppelter Ordner (`AddOns\MeinAddon\MeinAddon\MeinAddon.toc`). Dann lädt nichts.

## TOC-Datei

```
## Interface: 16001
## Title: MeinAddon
## Title-deDE: MeinAddon
## Notes: Kurzbeschreibung (Englisch)
## Notes-deDE: Kurzbeschreibung (Deutsch)
## Author: Name
## Version: 1.0.0
## Category: Interface Enhancements
## IconTexture: Interface\Icons\INV_Misc_QuestionMark
## SavedVariables: MeinAddonDB
## SavedVariablesPerCharacter: MeinAddonCharDB
## AddonCompartmentFunc: MeinAddon_OnCompartmentClick

Locales\enUS.lua
Locales\deDE.lua
Core.lua
Options.lua
```

### Wichtige Felder
| Feld | Bedeutung |
|---|---|
| `## Interface:` | Client-Version. Forever: **16001** (Community-Angabe, im Spiel prüfen mit `/dump (select(4, GetBuildInfo()))`). Mehrere Werte mit Komma sind erlaubt, z. B. `16001, 120107`, wenn dieselbe Datei auch für Retail gilt. Bei falscher Nummer gilt das Addon als veraltet und lädt nur mit „Veraltete Addons laden“. |
| `## Title:` / `## Notes:` | Name und Beschreibung in der Addon-Liste. Lokalisierbar mit Suffix `-deDE`. Farbcodes sind erlaubt, aber sparsam einsetzen. |
| `## SavedVariables:` | Globale Variablen, die accountweit gespeichert werden (`WTF\Account\<KONTO>\SavedVariables\MeinAddon.lua`) |
| `## SavedVariablesPerCharacter:` | Pro Charakter gespeichert. Für Charakterdaten nutzen, **nicht** Realm-Schlüssel (Realm ist in Forever leer) |
| `## Dependencies:` / `## OptionalDeps:` | Pflicht- bzw. optionale Abhängigkeiten. Optionale laden vorher, wenn vorhanden. |
| `## LoadOnDemand: 1` | Lädt erst über `C_AddOns.LoadAddOn(...)` |
| `## IconTexture:` / `## IconAtlas:` | Symbol in Addon-Liste und Kompartment |
| `## AddonCompartmentFunc:` | Globale Funktion für den Klick im Addon-Kompartment (Button an der Minikarte). Dazu gibt es `AddonCompartmentFuncOnEnter`/`OnLeave`. |
| `## Category:` / `## Group:` | Gruppierung in der Addon-Liste |
| `## X-...:` | Freie Metadaten, auslesbar mit `C_AddOns.GetAddOnMetadata(name, "X-...")` |

Dateien laden **in der aufgeführten Reihenfolge**. Lokalisierung und Bibliotheken kommen zuerst. Pfade nutzen `\` oder `/`. Ein `#` ohne zweites `#` leitet einen Kommentar ein.

### Flavor-spezifische TOC-Dateien
Retail kennt Suffixe wie `MeinAddon_Mainline.toc`, `_Vanilla.toc` und `_Classic.toc`, um pro Spielvariante eine eigene TOC zu laden. Für Forever ist die Lage **unklar**:
- Community-Berichte nennen `_Forever.toc` und `_Camelot.toc` als vom Client erkannt. Questie nutzt `_Forever.toc`.
- Der verbreitete BigWigs-Packager erkennt laut Issue in bff-wow nur `_Camelot.toc`.
- Blizzards eigene TOCs im Forever-Code nutzen keine Suffixe, sondern dateiweise Bedingungen wie `Camelot\ProjectConstants.lua [AllowLoadGameType camelot]`. Ob diese Syntax für Fremd-Addons freigegeben ist, ist nicht belegt.

**Empfehlung:** Für ein reines Forever-Addon **eine TOC ohne Suffix** mit `## Interface: 16001` verwenden. Das funktioniert sicher. Soll das Addon auch auf Retail oder Classic laufen, entweder Komma-Liste plus Laufzeit-Weiche (`WOW_PROJECT_ID`) oder getrennte Suffix-TOCs. Im zweiten Fall die Suffix-Erkennung im Spiel testen.

## SavedVariables richtig nutzen

Gespeicherte Variablen sind erst **nach** `ADDON_LOADED` für das eigene Addon verfügbar. Sie werden beim Ausloggen oder `/reload` geschrieben, nicht bei einem Absturz.

```lua
local addonName, ns = ...
local defaults = { profile = { scale = 1, locked = false }, version = 1 }

local function CopyDefaults(src, dst)
    for k, v in pairs(src) do
        if type(v) == "table" then
            dst[k] = type(dst[k]) == "table" and dst[k] or {}
            CopyDefaults(v, dst[k])
        elseif dst[k] == nil then
            dst[k] = v
        end
    end
    return dst
end

local f = CreateFrame("Frame")
f:RegisterEvent("ADDON_LOADED")
f:SetScript("OnEvent", function(self, event, name)
    if name ~= addonName then return end
    MeinAddonDB = CopyDefaults(defaults, MeinAddonDB or {})
    ns.db = MeinAddonDB
    self:UnregisterEvent("ADDON_LOADED")
    -- ab hier initialisieren
end)
```
- Gib dem Datenformat eine `version` und migriere beim Laden, wenn sich das Format ändert.
- Speichere keine Funktionen und keine Frames, und auch keine Secret Values (die werden nicht gespeichert bzw. `nil`).
- Halte die Daten klein. Riesige Tabellen verlängern Lade- und Ausloggzeit.

## Einstellungsmenü (moderne Settings-API)

Interface-Optionen hängen in Retail und Forever unter `Settings`. Das alte `InterfaceOptions_AddCategory` ist veraltet.

Einfach, mit vertikalem Layout und automatisch generierten Steuerelementen:
```lua
local category = Settings.RegisterVerticalLayoutCategory("MeinAddon")

local setting = Settings.RegisterAddOnSetting(category,
    "MeinAddon_Locked", "locked", ns.db.profile, Settings.VarType.Boolean,
    "Rahmen sperren", false)
setting:SetValueChangedCallback(function(_, value) ns:ApplyLock(value) end)
Settings.CreateCheckbox(category, setting, "Verhindert versehentliches Verschieben.")

Settings.RegisterAddOnCategory(category)
ns.settingsCategory = category
```
Öffnen: `Settings.OpenToCategory(ns.settingsCategory:GetID())`.

Eigener Frame als Seite: `Settings.RegisterCanvasLayoutCategory(frame, "MeinAddon")`, dann ebenfalls `Settings.RegisterAddOnCategory(category)`.

Die genauen Signaturen ändern sich gelegentlich. Vor der Nutzung im Forever-UI-Code nachsehen (`Blizzard_Settings_Shared`, Suche nach `RegisterAddOnSetting`), oder per Ausprobieren mit `/dump Settings.RegisterAddOnSetting`.

## Slash-Befehle

```lua
SLASH_MEINADDON1 = "/meinaddon"
SLASH_MEINADDON2 = "/ma"
SlashCmdList.MEINADDON = function(msg)
    msg = strtrim(msg or ""):lower()
    if msg == "" or msg == "config" then
        Settings.OpenToCategory(ns.settingsCategory:GetID())
    elseif msg == "reset" then
        -- …
    else
        print("|cff33ff99MeinAddon|r: /ma [config|reset]")
    end
end
```
Prüfe vorher, ob die Kurzform schon belegt ist (`/dump SlashCmdList` oder Kollisionen mit bekannten Addons).

## Lokalisierung

```lua
-- Locales/enUS.lua (zuerst laden, ist Fallback)
local _, ns = ...
ns.L = setmetatable({}, { __index = function(t, k) return k end })
local L = ns.L
L["Locked"] = "Locked"

-- Locales/deDE.lua
local _, ns = ...
if GetLocale() ~= "deDE" then return end
local L = ns.L
L["Locked"] = "Gesperrt"
```
Interne IDs und SavedVariables-Schlüssel nie übersetzen. Nur die angezeigten Texte.

## Bibliotheken

Ace3, LibStub, LibDataBroker, LibSharedMedia und ChatThrottleLib sind verbreitet. Benutze nur **Versionen mit Forever-Unterstützung**, denn ältere Classic-Versionen nutzen entfernte APIs. Bette sie unter `Libs\` ein und lade sie in der TOC vor dem eigenen Code. Für kleine Addons ist reines Lua ohne Bibliotheken meist einfacher und robuster.
