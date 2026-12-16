# Best Practices für Forever-Addons

## Code-Grundgerüst

```lua
local addonName, ns = ...          -- jede Datei bekommt Name und privaten Namespace
local L = ns.L

-- Häufig genutzte Globals lokal cachen (schneller, sicherer gegen Überschreiben)
local CreateFrame, C_Timer, pairs = CreateFrame, C_Timer, pairs

local events = CreateFrame("Frame")
events:SetScript("OnEvent", function(self, event, ...)
    local handler = ns[event]
    if handler then handler(ns, ...) end
end)
function ns:RegisterEvent(e) events:RegisterEvent(e) end
function ns:UnregisterEvent(e) events:UnregisterEvent(e) end
```

### Regeln und Gründe
- **Keine Globals.** Alles über `local` und `ns`. Ausnahmen: SavedVariables, `SLASH_*`, `SlashCmdList`, die `AddonCompartmentFunc` und Frame-Namen, die das UI braucht. Diese mit Addon-Präfix benennen (`MeinAddon_…`). Globals kollidieren mit anderen Addons und können Taint verbreiten.
- **Ereignisgesteuert statt Polling.** Auf `UNIT_HEALTH`, `BAG_UPDATE_DELAYED`, `PLAYER_TARGET_CHANGED` usw. reagieren. `OnUpdate` nur, wenn wirklich jeder Frame zählt, und dann gedrosselt:
  ```lua
  local elapsedSum = 0
  frame:SetScript("OnUpdate", function(_, elapsed)
      elapsedSum = elapsedSum + elapsed
      if elapsedSum < 0.1 then return end
      elapsedSum = 0
      -- Arbeit
  end)
  ```
  Besser für einmalige oder wiederholte Verzögerungen: `C_Timer.After(sek, fn)` bzw. `C_Timer.NewTicker(sek, fn)`.
- **Unit-Events filtern:** `frame:RegisterUnitEvent("UNIT_HEALTH", "player", "target")` statt alle Einheiten zu empfangen.
- **Event-Bündel entprellen:** Viele Events kommen in Schüben (`BAG_UPDATE`, `UNIT_AURA`). Per Flag und `C_Timer.After(0, …)` einmal pro Frame verarbeiten.
- **Tabellen wiederverwenden** statt in heißen Schleifen neue anzulegen. Das vermeidet Ruckler durch die Speicherbereinigung.
- **Initialisierung in der richtigen Phase:**
  - `ADDON_LOADED` (eigener Name): SavedVariables bereit, Einstellungen registrieren
  - `PLAYER_LOGIN`: Spielerinfos und die meisten APIs bereit, UI aufbauen
  - `PLAYER_ENTERING_WORLD`: bei jedem Ladebildschirm. Für zonenabhängige Dinge die Parameter `isInitialLogin, isReloadingUi` nutzen.
- **Kampf respektieren:** Vor jeder Änderung an geschützten Frames `InCombatLockdown()` prüfen und sonst auf `PLAYER_REGEN_ENABLED` verschieben. Mit Kampfdaten nur so arbeiten, wie `restriktionen.md` beschreibt.
- **Item- und Zauberdaten können noch fehlen.** `C_Item.GetItemInfo` liefert beim ersten Mal oft `nil`. Nutze `Item:CreateFromItemID(id):ContinueOnItemLoad(fn)` bzw. `Spell:CreateFromSpellID(id):ContinueOnSpellLoad(fn)`.
- **Keine Blizzard-Funktionen überschreiben.** `hooksecurefunc("Name", fn)`, `hooksecurefunc(tbl, "Methode", fn)` oder `frame:HookScript("OnShow", fn)` verwenden.
- **Fehler nicht verschlucken.** Kein großes `pcall` um alles. Fehler sollen sichtbar sein, damit man sie findet.

## Frames bauen

```lua
local f = CreateFrame("Frame", "MeinAddonFrame", UIParent, "BackdropTemplate")
f:SetSize(200, 60)
f:SetPoint("CENTER")
f:SetBackdrop({ bgFile = "Interface\\Tooltips\\UI-Tooltip-Background",
                edgeFile = "Interface\\Tooltips\\UI-Tooltip-Border",
                edgeSize = 12, insets = { left = 3, right = 3, top = 3, bottom = 3 } })
f:SetBackdropColor(0, 0, 0, 0.7)
f:SetMovable(true); f:EnableMouse(true); f:RegisterForDrag("LeftButton")
f:SetScript("OnDragStart", function(self) if not ns.db.profile.locked then self:StartMoving() end end)
f:SetScript("OnDragStop", function(self)
    self:StopMovingOrSizing()
    local point, _, relPoint, x, y = self:GetPoint()
    ns.db.profile.pos = { point, relPoint, x, y }
end)
```
- `SetBackdrop` braucht das Template `BackdropTemplate`.
- Positionen in SavedVariables speichern und bei `PLAYER_LOGIN` wiederherstellen.
- Wer will, dass der Nutzer den Rahmen über den Edit Mode verschiebt, braucht eine Bibliothek wie LibEditMode. Dann auf Forever-Unterstützung achten.
- Lua oder XML? Für kleine bis mittlere Addons reicht reines Lua und ist leichter zu lesen. XML lohnt sich für wiederverwendbare Templates (`<Frame name="MeinAddonRowTemplate" virtual="true">`).

## Debuggen und Testen

Im Spiel:
- Lua-Fehler sichtbar machen: `/console scriptErrors 1`. Besser ist das Addon **BugSack mit BugGrabber** (in einer Forever-Version).
- `/reload` lädt das UI neu und schreibt dabei SavedVariables.
- `/dump Ausdruck` gibt Werte aus, z. B. `/dump C_Spell.GetSpellInfo(17)`.
- `/fstack` zeigt Frames unter der Maus, `/etrace` zeigt Events live, `/tinspect Tabelle` öffnet den Tabellen-Inspektor.
- `/api` ist Blizzards eingebauter API-Browser (`Blizzard_APIDocumentation`), z. B. `/api C_Spell`.
- Interface-Nummer und Projekt prüfen: `/dump GetBuildInfo()` und `/dump WOW_PROJECT_ID`.
- Im Kampf, in einer Instanz und im Encounter testen, denn erst dort greifen Secret Values und Sperren.

Außerhalb des Spiels:
- `scripts/check_addon.py` aus diesem Skill für typische Forever-Fehler
- `luacheck` mit WoW-Globals, falls installiert
- Lua-Syntax prüfen: `luac -p datei.lua` (WoW nutzt Lua 5.1; `goto`, `//` und Bit-Operatoren aus 5.3 gibt es nicht)

## Leistung

- `/addoncpu` und das Leistungsfenster für Addons (`Blizzard_AddOnPerformance`) zeigen CPU- und Speicherverbrauch.
- Arbeit nur machen, wenn der Frame sichtbar ist (`if not f:IsShown() then return end`).
- Zeichenketten in heißen Pfaden nicht wiederholt zusammensetzen. Formatierung zwischenspeichern.

## Veröffentlichen

- Versionsnummer in `## Version` pflegen. Mit dem Packager kann man `@project-version@` nutzen.
- Bei CurseForge oder Wago das Spiel bzw. die Variante „Forever“ auswählen. Nur so finden Nutzer mit dem Forever-Client das Addon.
- In der Beschreibung ehrlich angeben, was im Kampf oder in Instanzen wegen der Einschränkungen nicht geht.
- Lizenz angeben. Fremden Code nur mit passender Lizenz übernehmen.
