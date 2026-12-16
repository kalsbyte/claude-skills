# Einschränkungen: Was Addons in WoW Forever dürfen und was nicht

Forever übernimmt die Addon-Einschränkungen von Midnight (Retail 12.x). Blizzard hat das so angekündigt, und der Forever-UI-Code (1.60.1) bestätigt es. Die Funktionsnamen unten stammen aus Blizzards generierter API-Doku im Forever-Zweig.

## Inhalt
1. Blizzards Linie in einem Satz
2. Secret Values
3. Restriktionsarten und wie man sie abfragt
4. Kampflog
5. Addon-Nachrichten
6. Kampfsperre, geschützte Funktionen, Taint
7. Erlaubte Alternativen von Blizzard
8. Rote Linien

## 1. Blizzards Linie

Kampfinformationen darf ein Addon **anzeigen**, aber nicht **wissen**. Ein Addon darf einen geheimen Lebenswert in einen Balken stecken. Es darf aber nicht `if hp < 0.3 then …` rechnen und daraus Entscheidungen ableiten. Automatische Zuweisungen, Zielmarkierungen oder „Lösungen“ für Mechaniken auf Basis von Live-Kampfdaten sind ausdrücklich unerwünscht.

## 2. Secret Values

### Was sie sind
Manche APIs geben in bestimmten Situationen statt einer normalen Zahl oder Zeichenkette einen **Secret Value** zurück, meist im Kampf, in Encountern, in PvP-Matches oder auf bestimmten Karten. In der API-Doku sind solche Funktionen mit `SecretReturns = true` markiert, z. B. `UnitHealth`. Ob ein Wert geheim wird, steuern Prädikate wie `SecretWhenInCombat`, `SecretWhenUnitHealthMaxRestricted`, `SecretWhenAurasRestricted`, `SecretWhenCooldownsRestricted`, `SecretInActivePvPMatch`, `SecretOnRestrictedMaps` und `SecretInChatMessagingLockdown`.

`C_Secrets.HasSecretRestrictions()` sagt, ob der Build Secret-Einschränkungen überhaupt aktiv hat. In Forever ist das zu erwarten. Wenn die Funktion `false` liefert, gibt keine API Secrets zurück.

### Was man mit ihnen nicht kann (in Addon-Code, also „tainted“)
Rechnen, vergleichen, verzweigen, als Tabellenschlüssel nutzen, Zeichenketten zerlegen oder zusammensetzen. Solche Operationen werfen einen Lua-Fehler.

### Was man kann
An Widget-Setter weiterreichen, die ausdrücklich Secrets annehmen (`SecretArguments = "AllowedWhenTainted"`). Belegt sind:
- `FontString:SetText(secret)`
- `StatusBar:SetMinMaxValues(min, max)` und `StatusBar:SetValue(secret)`

Bei anderen Settern vorher in der Doku das Feld `SecretArguments` prüfen:
- `"AllowedWhenTainted"`: Addons dürfen Secrets übergeben.
- `"AllowedWhenUntainted"`: nur Blizzards eigener (sicherer) Code darf Secrets übergeben. Das ist der Standard.
- `"NotAllowed"`: niemand darf Secrets übergeben, z. B. `C_ChatInfo.SendAddonMessage`.

### Prüffunktionen (global)
| Funktion | Zweck |
|---|---|
| `issecretvalue(v)` | true, wenn `v` geheim ist |
| `issecrettable(t)` | true, wenn die Tabelle oder ihre Inhalte geheim sind |
| `canaccessvalue(v)` | darf die aufrufende Funktion mit `v` arbeiten? |
| `canaccesssecrets()` | darf der aktuelle Kontext überhaupt mit Secrets arbeiten? |
| `canaccesstable(t)` / `canaccessallvalues(...)` | dito für Tabellen bzw. mehrere Werte |
| `scrub(...)` | ersetzt geheime oder nicht-primitive Werte durch `nil` |
| `secretwrap(...)` | macht Werte geheim (selten nötig) |

### Muster: sicher anzeigen
```lua
local function UpdateHealth(bar, unit)
    local cur, max = UnitHealth(unit), UnitHealthMax(unit)
    bar:SetMinMaxValues(0, max)   -- nimmt Secrets an
    bar:SetValue(cur)             -- nimmt Secrets an
    if issecretvalue(cur) or issecretvalue(max) then
        bar.text:SetText(cur)     -- nur roh anzeigen, nicht formatieren
    else
        bar.text:SetFormattedText("%d / %d (%.0f%%)", cur, max, cur / max * 100)
    end
end
```

### Muster: Logik nur außerhalb der Restriktion
```lua
local function SafeNumber(v)
    if issecretvalue(v) then return nil end
    return v
end
```
Bei `nil` überspringt das Addon die Logik oder wartet auf das Ende der Restriktion (siehe Abschnitt 3). Rate keinen Ersatzwert.

### Weitere Werkzeuge für Anzeigen
Für Countdown- und Farbdarstellung ohne eigenes Rechnen gibt es Duration- und Curve-Objekte: `C_DurationUtil.CreateDuration`, `C_DurationUtil.CreateDurationTextBinding`, `C_CurveUtil.CreateCurve`, `C_CurveUtil.CreateColorCurve`, `C_CurveUtil.EvaluateColorFromBoolean`. Der Client wertet sie intern aus, also auch mit geheimen Eingaben. Signaturen vor Gebrauch in der Doku nachsehen (`LuaDurationObjectAPIDocumentation.lua`, `LuaCurveObjectAPIDocumentation.lua`).

## 3. Restriktionsarten abfragen

`Enum.AddOnRestrictionType`: `Combat` (0), `Encounter` (1), `ChallengeMode` (2), `PvPMatch` (3), `Map` (4), `Chat` (5).

```lua
local f = CreateFrame("Frame")
f:RegisterEvent("ADDON_RESTRICTION_STATE_CHANGED")
f:SetScript("OnEvent", function(_, _, rType, state)
    if rType == Enum.AddOnRestrictionType.Combat
       and state == Enum.AddOnRestrictionState.Inactive then
        -- Kampf-Restriktion vorbei: aufgeschobene Arbeit erledigen
    end
end)

if C_RestrictedActions.IsAddOnRestrictionActive(Enum.AddOnRestrictionType.Encounter) then
    -- im Boss-Encounter: keine Logik auf Kampfdaten
end
```
Zustände: `Inactive` (0), `Activating` (1, nur während das Event verschickt wird), `Active` (2). Während `ADDON_RESTRICTION_STATE_CHANGED` liefert `IsAddOnRestrictionActive` immer `false`. Nutze dort den mitgelieferten `state`.

## 4. Kampflog

- `COMBAT_LOG_EVENT_UNFILTERED` und `COMBAT_LOG_EVENT` sind als `HasRestrictions = true` markiert. Laut Addon-Autoren wirft das Registrieren aus Addon-Code einen Fehler.
- `CombatLogGetCurrentEventInfo` ist kein normales Addon-API mehr. Die Funktion liegt jetzt in `C_CombatLogSecure` (`Environment = "SecureOnly"`), also nur für Blizzards eigenen Code. Der alte Name existiert noch als Kompatibilitäts-Alias (`Blizzard_DeprecatedCombatLog`, nur mit CVar `loadDeprecationFallbacks`) und ist laut Blizzard „intentionally“ ohne Ersatz für Addons. Nicht verwenden.
- `C_CombatLog.IsCombatLogRestricted()` meldet die Sperre.
- Ersatz: Unit-Events wie `UNIT_HEALTH`, `UNIT_AURA`, `UNIT_SPELLCAST_*`, `UNIT_POWER_UPDATE`, `PLAYER_REGEN_DISABLED`/`PLAYER_REGEN_ENABLED` und `ENCOUNTER_START`/`ENCOUNTER_END`. Rechne damit, dass ihre Nutzdaten im Kampf geheim sind.
- Eigene Schadens- oder Heilungsmesser sind praktisch nicht mehr möglich. Blizzards Schadensmesser (`C_DamageMeter`) ist der vorgesehene Weg.

## 5. Addon-Nachrichten

- `C_ChatInfo.RegisterAddonMessagePrefix(prefix)` einmal beim Laden, dann `C_ChatInfo.SendAddonMessage(prefix, msg, chatType, target)`.
- Der Rückgabewert ist `Enum.SendAddonMessageResult`. Immer prüfen. Relevante Werte: `Success` (0), `AddonMessageThrottle` (3), `ChannelThrottle` (8), **`AddOnMessageLockdown` (11)**: Nachrichten sind gerade gesperrt.
- Die Sperre hängt an der Restriktion `Chat`. Ob sie in jeder Instanz oder nur in aktiven Encountern greift, berichten Quellen widersprüchlich. Behandle `AddOnMessageLockdown` als normalen Fall: Nachricht puffern und nach `ADDON_RESTRICTION_STATE_CHANGED` (Typ `Chat`, `Inactive`) senden.
- Secrets dürfen **nie** in Nachrichten (`SecretArguments = "NotAllowed"`).
- Drosselung einhalten. Eine Bibliothek wie ChatThrottleLib nimmt einem das ab.

## 6. Kampfsperre, geschützte Funktionen, Taint

Das gilt unverändert wie seit Jahren in Retail:

- `InCombatLockdown()` ist im Kampf `true`. Dann dürfen Addons geschützte Frames nicht anzeigen, verstecken, verschieben oder umkonfigurieren: sichere Aktionsbuttons, Einheitenrahmen, `SetAttribute`, `SetBinding*`, `RegisterStateDriver`.
- Muster: Änderung merken und bei `PLAYER_REGEN_ENABLED` ausführen.
- Zauber wirken nur über Klicks auf sichere Templates (`SecureActionButtonTemplate`) mit vorher gesetzten Attributen, nie per Funktionsaufruf aus Lua.
- Blizzard-Funktionen nicht überschreiben. Stattdessen `hooksecurefunc(...)` oder `frame:HookScript(...)` verwenden. Überschreiben verbreitet Taint und führt zu „Aktion blockiert“-Fehlern (`ADDON_ACTION_BLOCKED`, `ADDON_ACTION_FORBIDDEN`).
- `C_RestrictedActions.CheckAllowProtectedFunctions(frame, true)` prüft vorher still, ob ein Aufruf erlaubt wäre.

## 7. Erlaubte Alternativen von Blizzard

| Bedarf | Blizzard-Weg |
|---|---|
| Schaden/Heilung anzeigen | Eingebauter Schadensmesser. API: `C_DamageMeter.IsDamageMeterAvailable`, `GetCombatSessionFromType`, `GetAvailableCombatSessions` … |
| Abklingzeiten/Buffs überwachen | Cooldown-Manager. API: `C_CooldownViewer.IsCooldownViewerAvailable`, `GetCooldownViewerCategorySet`, `GetCooldownViewerCooldownInfo` … |
| Bosswarnungen | Blizzards Encounter-Timeline und -Warnungen (`C_EncounterTimeline`, `C_EncounterWarnings`) |
| Rahmen positionieren | Edit Mode |

Ein Addon darf diese Systeme ergänzen, z. B. umgestalten oder Einstellungen speichern. Es darf sie nicht nachbauen, indem es Restriktionen umgeht.

## 8. Rote Linien

Diese Dinge nicht bauen, auch nicht auf Nachfrage. Erkläre stattdessen, warum es nicht geht, und biete eine erlaubte Variante an:

- Secret Values entschlüsseln, erraten oder per Seitenkanal rekonstruieren, etwa aus Balkenbreiten, Texturkoordinaten oder Timing
- Kampfentscheidungen automatisieren (Rotationshelfer, die Logik auf geheimen Werten ausführen, automatische Ziel- oder Markierungswahl)
- Layer erkennen oder gezielt wechseln, Realm aus GUIDs extrahieren
- Externe Programme, die das Spiel steuern oder Speicher lesen. Das ist kein Addon und verstößt gegen die Nutzungsbedingungen.
