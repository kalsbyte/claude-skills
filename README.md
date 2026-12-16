# claude-skills

Meine Skills für [Claude Code](https://claude.com/claude-code), gebündelt als Plugin-Marktplatz. Jedes Thema ist ein eigenes Plugin und lässt sich einzeln installieren.

## Plugins

| Plugin | Inhalt | Skills |
|---|---|---|
| `smart-home` | Home Assistant und Smart Home | `ha-automation` |
| `wow-forever` | WoW Forever (Classic Plus): Coach für Priester und Hexenmeister sowie Addon-Entwicklung mit Vorlage und Prüfskript | `wow-forever-coach`, `wow-forever-addon-dev` |

## Installation

In Claude Code:

```
/plugin marketplace add kalsbyte/claude-skills
/plugin install smart-home@kalsbyte
/plugin install wow-forever@kalsbyte
```

Beim WoW-Coach am besten danach `references/spieler-profil.md` mit deinen Charakteren ausfüllen. Sonst fragt der Coach im Gespräch nach.

## Aufbau

```
.claude-plugin/marketplace.json      Liste aller Plugins
plugins/<thema>/
  .claude-plugin/plugin.json         Name, Beschreibung, Version
  skills/<skill>/SKILL.md            Der Skill selbst
  skills/<skill>/references/         optional: Nachschlagewissen
  skills/<skill>/scripts/            optional: Hilfsskripte
```

### Neuen Skill hinzufügen

1. Ordner `plugins/<thema>/skills/<skill-name>/` anlegen.
2. `SKILL.md` mit Frontmatter (`name`, `description`) schreiben. Der Ordnername muss gleich `name` sein.
3. Neues Thema? Plugin-Ordner mit `.claude-plugin/plugin.json` anlegen und in `marketplace.json` eintragen.
4. Bei Änderungen die `version` in `plugin.json` erhöhen.

## Keine Geheimnisse

Dieses Repo ist öffentlich. Passwörter, Tokens, API-Keys, interne URLs oder IP-Adressen gehören nicht hinein, auch nicht in Beispielen. Stattdessen Platzhalter wie `<DEIN_TOKEN>` oder `!secret name` verwenden.

Schutz auf drei Ebenen:

- **`.gitignore`** schließt typische Geheimnis-Dateien aus (`.env`, `secrets.yaml`, Schlüssel, `*.tfvars`, `*.tfstate`, kubeconfig).
- **GitHub Push-Schutz** blockiert Pushes, die bekannte Token-Formate enthalten.
- **Gitleaks** prüft bei jedem Push und Pull Request die ganze Historie (`.github/workflows/secret-scan.yml`).

Ist trotzdem ein Geheimnis hochgeladen worden: **sofort beim Anbieter widerrufen bzw. ändern.** Löschen aus dem Repo reicht nicht, es steht weiter in der Historie.

## Lizenz

[MIT](LICENSE)
