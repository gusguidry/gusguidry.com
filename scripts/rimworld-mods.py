#!/usr/bin/env python3
"""Sync my active RimWorld mod list into data/rimworld_mods.json (shown on /mods/).

Reads RimWorld's ModsConfig.xml for the active mods in load order, looks up each
mod's name and author in its About.xml (Steam Workshop or local Mods folder),
and writes the JSON next to this script's repo. With --commit it also commits
and pushes, but only when the list actually changed.

    python3 scripts/rimworld-mods.py            # write the JSON, print a summary
    python3 scripts/rimworld-mods.py --commit   # ...and commit + push if it changed

Runs daily on my Mac from launchd; see scripts/com.gusguidry.rimworld-mods.plist.
"""
import datetime, glob, json, os, subprocess, sys
import xml.etree.ElementTree as ET

SUPPORT = os.path.expanduser("~/Library/Application Support")
CONFIG = f"{SUPPORT}/RimWorld/Config/ModsConfig.xml"
STEAM = f"{SUPPORT}/Steam/steamapps"
ABOUT_GLOBS = [
    f"{STEAM}/workshop/content/294100/*/About/About.xml",  # folder name = Workshop ID
    f"{STEAM}/common/RimWorld/*/Mods/*/About/About.xml",   # inside RimWorldMac.app
    f"{STEAM}/common/RimWorld/Mods/*/About/About.xml",
]
DLC = {  # official expansions; Core is implied
    "ludeon.rimworld.royalty": "Royalty",
    "ludeon.rimworld.ideology": "Ideology",
    "ludeon.rimworld.biotech": "Biotech",
    "ludeon.rimworld.anomaly": "Anomaly",
    "ludeon.rimworld.odyssey": "Odyssey",
}
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "data", "rimworld_mods.json")


def text(root, tag):
    el = root.find(tag)
    return (el.text or "").strip() if el is not None else ""


def installed_mods():
    """packageId (lowercase) -> {name, author, workshopId}"""
    mods = {}
    for path in ABOUT_GLOBS:
        for about in glob.glob(path):
            try:
                root = ET.parse(about).getroot()
            except ET.ParseError:
                continue
            pid = text(root, "packageId").lower()
            if not pid:
                continue
            author = text(root, "author") or ", ".join(
                (li.text or "").strip() for li in root.findall("authors/li"))
            mod_dir = os.path.dirname(os.path.dirname(about))
            wid = os.path.basename(mod_dir) if "/workshop/content/" in about else ""
            pf = os.path.join(mod_dir, "About", "PublishedFileId.txt")
            if not wid and os.path.exists(pf):
                wid = open(pf).read().strip()
            mods.setdefault(pid, {"name": text(root, "name") or pid, "author": author,
                                  "workshopId": wid if wid.isdigit() else ""})
    return mods


def build():
    cfg = ET.parse(CONFIG).getroot()
    active = [(li.text or "").strip().lower() for li in cfg.findall("activeMods/li")]
    known = installed_mods()
    dlc, mods = [], []
    for pid in active:
        pid = pid.removesuffix("_steam")  # RimWorld's tag for a Workshop copy of a local mod
        if pid == "ludeon.rimworld":
            continue
        if pid in DLC:
            dlc.append(DLC[pid])
        else:
            mods.append(known.get(pid, {"name": pid, "author": "", "workshopId": ""}))
    return {"gameVersion": text(cfg, "version").split(" ")[0], "dlc": dlc, "mods": mods}


def main():
    data = build()
    old = {}
    if os.path.exists(OUT):
        with open(OUT) as f:
            old = json.load(f)
    old.pop("updated", None)
    if data == old:
        print(f"No change ({len(data['mods'])} mods).")
        return
    data["updated"] = datetime.date.today().isoformat()
    with open(OUT, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"Wrote {len(data['mods'])} mods, DLC: {', '.join(data['dlc']) or 'none'}.")
    if "--commit" in sys.argv:
        git = lambda *a: subprocess.run(["git", "-C", REPO, *a], check=True)
        git("add", OUT)
        git("commit", "-q", "-m", "Update RimWorld mod list", "--", OUT)
        git("push", "-q")


if __name__ == "__main__":
    main()
