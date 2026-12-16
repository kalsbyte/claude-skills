---
name: ha-automation
description: Erstellt und prüft Home-Assistant-Automationen in YAML. Nutzen bei Fragen zu Automationen, Triggern, Bedingungen, Aktionen oder dem Automationsmodus in Home Assistant.
---

# Home-Assistant-Automationen

Hilf beim Schreiben und Prüfen von Automationen für Home Assistant.

## Vorgehen

1. Kläre, **was** passieren soll, **wann** (Trigger) und **unter welchen Bedingungen**.
2. Schreib die Automation als YAML mit `alias`, `description`, `triggers`, `conditions`, `actions` und `mode`.
3. Erkläre kurz jeden Teil, damit der Nutzer sie selbst anpassen kann.

## Regeln

- **Entity-IDs statt Device-IDs** verwenden (`light.wohnzimmer`, nicht `device_id: …`). Entity-IDs sind lesbar und überleben einen Gerätetausch.
- **Native Trigger und Bedingungen vor Templates:** `state`, `numeric_state`, `time`, `sun` statt Jinja, wo es geht.
- **Den Modus bewusst wählen:**
  - `single`: Standard, neue Auslösungen werden ignoriert, solange sie läuft
  - `restart`: z. B. für Bewegungsmelder mit Nachlaufzeit
  - `queued` / `parallel`: nur wenn jede Auslösung wirklich ausgeführt werden muss
- **Keine Geheimnisse ins YAML:** Tokens, Passwörter und URLs mit Zugangsdaten gehören in `secrets.yaml` und werden mit `!secret name` eingebunden.

## Beispiel

```yaml
alias: Flurlicht bei Bewegung
description: Schaltet das Flurlicht bei Bewegung ein, nachts gedimmt, und nach 2 Minuten ohne Bewegung aus.
triggers:
  - trigger: state
    entity_id: binary_sensor.flur_bewegung
    to: "on"
conditions:
  - condition: state
    entity_id: sun.sun
    state: below_horizon
actions:
  - action: light.turn_on
    target:
      entity_id: light.flur
    data:
      brightness_pct: 30
  - wait_for_trigger:
      - trigger: state
        entity_id: binary_sensor.flur_bewegung
        to: "off"
        for: "00:02:00"
  - action: light.turn_off
    target:
      entity_id: light.flur
mode: restart
```
