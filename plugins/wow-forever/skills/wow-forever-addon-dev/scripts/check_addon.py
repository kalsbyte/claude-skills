#!/usr/bin/env python3
"""Statische Prüfung eines WoW-Forever-Addons.

Aufruf:  python3 check_addon.py <Addon-Ordner> [--interface 16001]

Findet typische Forever-Fehler: TOC-Probleme, fehlende Dateien, Classic- bzw.
veraltete APIs, Kampflog-Nutzung, Realm-Abhängigkeit, versehentliche Globals und
Lua-Syntaxfehler (falls luac vorhanden). Ersetzt keinen Test im Spiel.
Exit-Code 1, wenn Fehler (ERROR) gefunden wurden.
"""
import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

DEFAULT_INTERFACE = "16001"

# (Regex, Stufe, Meldung)
API_RULES = [
    (r"\bCombatLogGetCurrentEventInfo\b", "ERROR",
     "CombatLogGetCurrentEventInfo ist SecureOnly (C_CombatLogSecure) – für Addons nicht nutzbar."),
    (r"(?<![\w.:])GetSpellInfo\s*\(", "ERROR",
     "Globales GetSpellInfo gibt es nicht mehr: C_Spell.GetSpellInfo(id) (liefert Tabelle)."),
    (r"(?<![\w.:])GetSpellCooldown\s*\(", "ERROR", "-> C_Spell.GetSpellCooldown(id) (Tabelle)."),
    (r"(?<![\w.:])GetSpellTexture\s*\(", "ERROR", "-> C_Spell.GetSpellTexture(id)."),
    (r"(?<![\w.:])GetSpellCharges\s*\(", "ERROR", "-> C_Spell.GetSpellCharges(id) (Tabelle)."),
    (r"(?<![\w.:])Unit(Aura|Buff|Debuff)\s*\(", "ERROR",
     "UnitAura/UnitBuff/UnitDebuff: Aliase nur für Classic geladen -> C_UnitAuras.GetAuraDataByIndex / GetPlayerAuraBySpellID."),
    (r"(?<![\w.:])GetItemInfo\s*\(", "WARN", "-> C_Item.GetItemInfo(id); kann zuerst nil liefern (ContinueOnItemLoad)."),
    (r"(?<![\w.:])GetItemCount\s*\(", "WARN", "-> C_Item.GetItemCount(id)."),
    (r"(?<![\w.:])GetContainer(NumSlots|ItemInfo|ItemLink|NumFreeSlots)\s*\(", "ERROR", "-> C_Container.*"),
    (r"(?<![\w.:])(GetAddOnMetadata|IsAddOnLoaded|LoadAddOn|GetNumAddOns|GetAddOnInfo|EnableAddOn|DisableAddOn)\s*\(", "ERROR",
     "-> C_AddOns.* verwenden."),
    (r"(?<![\w.:])(SendAddonMessage|RegisterAddonMessagePrefix)\s*\(", "ERROR",
     "-> C_ChatInfo.SendAddonMessage / C_ChatInfo.RegisterAddonMessagePrefix (Rückgabewert prüfen!)."),
    (r"\bInterfaceOptions_AddCategory\b|\bInterfaceOptionsFrame_OpenToCategory\b", "ERROR",
     "Alte Optionen-API -> Settings.RegisterCanvasLayoutCategory / RegisterVerticalLayoutCategory + Settings.RegisterAddOnCategory."),
    (r"\bEasyMenu\b|\bUIDropDownMenu_\w+", "WARN",
     "Alte Dropdown-API -> MenuUtil.CreateContextMenu bzw. WowStyle1DropdownTemplate."),
    (r"\bGetRealmName\s*\(|\bGetRealmID\s*\(|\bGetNormalizedRealmName\s*\(", "WARN",
     "Realm ist in Forever leer (\"\"/0). Nicht als Schlüssel oder für Logik verwenden."),
    (r"WOW_PROJECT_ID\s*==\s*WOW_PROJECT_CLASSIC", "WARN",
     "Forever ist nicht WOW_PROJECT_CLASSIC, sondern WOW_PROJECT_CAMELOT."),
    (r"\bgetglobal\s*\(|\bsetglobal\s*\(", "ERROR", "-> _G[name]."),
    (r"\btable\.getn\b", "ERROR", "-> #t (Lua 5.1)."),
    (r"\bstring\.gfind\b", "ERROR", "-> string.gmatch."),
    (r"(?<![\w.:])this\s*[:.]", "WARN", "'this' (Vanilla-1.12-Stil) existiert nicht -> self-Parameter."),
    (r"(?<![\w.])arg1\b", "WARN", "'arg1'-Globals (Vanilla-Stil) -> Handler-Parameter (self, event, ...)."),
    (r"\bSetBackdrop\s*\(", "INFO", "SetBackdrop braucht das Template \"BackdropTemplate\" in CreateFrame."),
    (r"\bUnit(Health|HealthMax|Power|PowerMax)\s*\(", "INFO",
     "Kann im Kampf Secret Values liefern: nicht rechnen/vergleichen ohne issecretvalue()-Prüfung."),
    (r"\bLayer\w*|\blayer\b", "INFO", "Hinweis: Layer-Erkennung/-Wechsel ist in Forever unerwünscht und wird per API gebrochen."),
    (r"//|\bgoto\b|<<|>>", "INFO", "Mögliche Lua-5.2+/5.3-Syntax (WoW nutzt Lua 5.1) – prüfen, ob in Strings/Kommentaren."),
]

KNOWN_GLOBAL_OK = re.compile(r"^(SLASH_\w+|SlashCmdList|BINDING_\w+|_G)$")


def parse_toc(toc_path):
    meta, files = {}, []
    for raw in toc_path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("##"):
            m = re.match(r"##\s*([^:]+):\s*(.*)", line)
            if m:
                meta[m.group(1).strip()] = m.group(2).strip()
        elif line.startswith("#"):
            continue
        else:
            files.append(re.sub(r"\s*\[.*\]\s*$", "", line))
    return meta, files


def strip_lua_comments(src):
    src = re.sub(r"--\[(=*)\[.*?\]\1\]", lambda m: "\n" * m.group(0).count("\n"), src, flags=re.S)
    return re.sub(r"--[^\n]*", "", src)


# Regeln, die auch in Strings greifen müssen (Event-Namen stehen in Anführungszeichen)
STRING_RULES = [
    (r"\bCOMBAT_LOG_EVENT(_UNFILTERED)?\b", "ERROR",
     "Kampflog-Event ist für Addons gesperrt (HasRestrictions). Unit-Events oder C_DamageMeter nutzen."),
]


def strip_lua_comments_and_strings(src):
    # grob: Block-Kommentare, Zeilenkommentare, lange Strings, normale Strings entfernen
    src = re.sub(r"--\[(=*)\[.*?\]\1\]", lambda m: "\n" * m.group(0).count("\n"), src, flags=re.S)
    src = re.sub(r"\[(=*)\[.*?\]\1\]", lambda m: "\n" * m.group(0).count("\n"), src, flags=re.S)
    src = re.sub(r"--[^\n]*", "", src)
    src = re.sub(r'"(?:\\.|[^"\\\n])*"', '""', src)
    src = re.sub(r"'(?:\\.|[^'\\\n])*'", "''", src)
    return src


def find_globals(code, saved_vars, compartment_funcs):
    """Grobe Heuristik: nur Zuweisungen 'name =' / 'function name(' am Zeilenanfang ohne local.
    Globals innerhalb von Funktionen (eingerückt) findet sie nicht – dafür luacheck nutzen."""
    found = set()
    for m in re.finditer(r"^(?!\s*local\b)\s*function\s+([A-Za-z_]\w*)\s*\(", code, flags=re.M):
        found.add(m.group(1))
    for m in re.finditer(r"^([A-Za-z_]\w*)\s*=(?!=)", code, flags=re.M):
        found.add(m.group(1))
    allowed = set(saved_vars) | set(compartment_funcs)
    return sorted(g for g in found if g not in allowed and not KNOWN_GLOBAL_OK.match(g))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("addon_dir")
    ap.add_argument("--interface", default=DEFAULT_INTERFACE, help="erwartete Interface-Nummer (Standard 16001)")
    args = ap.parse_args()

    root = Path(args.addon_dir).resolve()
    findings = []  # (level, where, msg)

    def add(level, where, msg):
        findings.append((level, where, msg))

    if not root.is_dir():
        print(f"Kein Ordner: {root}")
        return 2

    tocs = sorted(root.glob("*.toc"))
    if not tocs:
        add("ERROR", root.name, "Keine .toc-Datei im Addon-Ordner.")
    plain = root / f"{root.name}.toc"
    if tocs and not plain.exists() and not any(t.stem.startswith(root.name + "_") for t in tocs):
        add("ERROR", root.name, f"TOC-Name passt nicht zum Ordnernamen ({root.name}.toc erwartet).")
    nested = root / root.name
    if nested.is_dir() and list(nested.glob("*.toc")):
        add("ERROR", root.name, "Doppelter Ordner (AddOns\\X\\X\\X.toc) – so lädt WoW nichts.")

    saved_vars, compartment = [], []
    listed = set()
    for toc in tocs:
        meta, files = parse_toc(toc)
        iface = meta.get("Interface", "")
        ifaces = [i.strip() for i in iface.split(",") if i.strip()]
        if not ifaces:
            add("ERROR", toc.name, "## Interface fehlt.")
        elif args.interface not in ifaces and not toc.stem.lower().endswith(("_mainline", "_vanilla", "_classic", "_cata", "_mists", "_tbc", "_wrath")):
            add("ERROR", toc.name, f"## Interface: {iface} – für Forever wird {args.interface} erwartet "
                                   "(im Spiel prüfen: /dump (select(4, GetBuildInfo()))).")
        if "Title" not in meta:
            add("WARN", toc.name, "## Title fehlt.")
        if toc.stem.lower().endswith(("_forever", "_camelot")):
            add("INFO", toc.name, "Suffix-TOC für Forever: Erkennung ist nicht offiziell dokumentiert – im Spiel testen "
                                  "oder zusätzlich eine TOC ohne Suffix anbieten.")
        for key in ("SavedVariables", "SavedVariablesPerCharacter"):
            saved_vars += [v.strip() for v in meta.get(key, "").split(",") if v.strip()]
        for key in ("AddonCompartmentFunc", "AddonCompartmentFuncOnEnter", "AddonCompartmentFuncOnLeave"):
            if meta.get(key):
                compartment.append(meta[key])
        for f in files:
            rel = f.replace("\\", "/")
            listed.add(rel.lower())
            if not (root / rel).exists():
                add("ERROR", toc.name, f"Datei aus TOC fehlt: {f}")

    lua_files = sorted(p for p in root.rglob("*.lua") if "Libs" not in p.parts and "libs" not in p.parts)
    for p in sorted(root.rglob("*.lua")) + sorted(root.rglob("*.xml")):
        rel = p.relative_to(root).as_posix().lower()
        if "libs/" in rel:
            continue
        if rel not in listed:
            # XML kann Lua per <Script file=...> einbinden
            add("INFO", p.relative_to(root).as_posix(), "Nicht in der TOC aufgeführt (ok, wenn per XML eingebunden).")

    all_globals = {}
    for p in lua_files:
        rel = p.relative_to(root).as_posix()
        src = p.read_text(encoding="utf-8", errors="replace")
        code = strip_lua_comments_and_strings(src)
        lines = code.splitlines()
        raw_lines = strip_lua_comments(src).splitlines()
        for pattern, level, msg in STRING_RULES:
            rx = re.compile(pattern)
            hits = [i + 1 for i, line in enumerate(raw_lines) if rx.search(line)]
            if hits:
                add(level, f"{rel}:{', '.join(map(str, hits[:8]))}", msg)
        for pattern, level, msg in API_RULES:
            rx = re.compile(pattern)
            hits = [i + 1 for i, line in enumerate(lines) if rx.search(line)]
            if hits:
                shown = ", ".join(map(str, hits[:8])) + (" …" if len(hits) > 8 else "")
                add(level, f"{rel}:{shown}", msg)
        for g in find_globals(code, saved_vars, compartment):
            all_globals.setdefault(g, []).append(rel)
        if "local addonName, ns = ..." not in src and "= ..." not in src:
            add("INFO", rel, "Kein privater Namespace (local addonName, ns = ...) gefunden.")

    for g, files in sorted(all_globals.items()):
        add("WARN", ", ".join(files), f"Mögliche globale Variable/Funktion '{g}' – lokal machen oder mit Addon-Präfix benennen.")

    luac = shutil.which("luac5.1") or shutil.which("luac")
    if luac:
        for p in lua_files:
            r = subprocess.run([luac, "-p", str(p)], capture_output=True, text=True)
            if r.returncode != 0:
                add("ERROR", p.relative_to(root).as_posix(), "Syntaxfehler: " + (r.stderr or r.stdout).strip())
    else:
        add("INFO", "-", "luac nicht gefunden – Lua-Syntax nicht geprüft.")

    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    findings.sort(key=lambda f: order[f[0]])
    for level, where, msg in findings:
        print(f"[{level}] {where}: {msg}")
    n_err = sum(1 for f in findings if f[0] == "ERROR")
    n_warn = sum(1 for f in findings if f[0] == "WARN")
    print(f"\n{n_err} Fehler, {n_warn} Warnungen – statische Prüfung, Test im Spiel bleibt nötig.")
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
