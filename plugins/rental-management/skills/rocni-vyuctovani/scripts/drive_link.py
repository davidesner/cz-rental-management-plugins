#!/usr/bin/env python3
"""Převede soubory na hodnotu dokladu (`documentRef`) pro MCP zápis.

Soubor, který Google Drive for desktop zná, dostane přímý odkaz na Drive. Ten otevře
každý, kdo má k souboru na Drivu přístup. Ostatní soubory zůstanou jako absolutní cesta.
Nepotřebuje síť ani přihlášení. ID souboru hledá na dvou místech:

1. Rozšířený atribut souboru - soubory v připojeném "My Drive"
   (~/Library/CloudStorage/GoogleDrive-<účet>/...).
2. Lokální databáze synchronizace Drive for desktop - složky synchronizované do
   "Computers" (nastavení "My Mac" / "Můj Mac"). Databáze je nedokumentovaná; když se
   její formát změní, skript tiše spadne zpět na cestu.

    python3 drive_link.py <soubor> [<soubor> ...]

Vypíše JSON pole, pro každý soubor jedno z:
  {"path", "documentRef": "https://drive.google.com/file/d/<id>/view", "source": "drive"}
  {"path", "documentRef": "<absolutní cesta>", "source": "path", "reason": "outside-drive" | "pending"}
  {"path", "error"}
"pending" = Drive soubor zná, ale ještě ho nenahrál. Spusť znovu po dokončení synchronizace.
Exit 1, když některý soubor neexistuje.
"""
import json
import os
import re
import sqlite3
import subprocess
import sys
import unicodedata
from pathlib import Path

DRIVE_ID_ATTR = "com.google.drivefs.item-id#S"
DRIVEFS_DIR = Path.home() / "Library" / "Application Support" / "Google" / "DriveFS"
_ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")


def _valid_id(value):
    if value is None:
        return None
    value = value.strip()
    return value if _ID_RE.match(value) else None


def _xattr_reader(path):
    """ID z atributu přes macOS `xattr`, None když atribut chybí."""
    proc = subprocess.run(
        ["xattr", "-p", DRIVE_ID_ATTR, str(path)],
        capture_output=True, text=True, check=False,
    )
    return proc.stdout if proc.returncode == 0 else None


def read_drive_id(path, reader=_xattr_reader):
    """ID z atributu souboru, nebo None (atribut chybí, není `xattr`, nesmyslná hodnota)."""
    try:
        return _valid_id(reader(path))
    except OSError:
        return None


def _nfc(name):
    return unicodedata.normalize("NFC", name or "")


def _connect_ro(db):
    return sqlite3.connect(f"{db.as_uri()}?mode=ro", uri=True)


def _mirror_lookup(path, drivefs_dir):
    """(známý, id) z databází synchronizace všech účtů. Známý bez id = čeká na nahrání."""
    try:
        inode = os.stat(path).st_ino
        accounts = sorted(p for p in Path(drivefs_dir).iterdir() if p.is_dir())
    except OSError:
        return False, None
    name = _nfc(Path(path).name)
    known = False
    for acc in accounts:
        mirror, meta = acc / "mirror_sqlite.db", acc / "mirror_metadata_sqlite.db"
        if not (mirror.is_file() and meta.is_file()):
            continue
        try:
            with _connect_ro(mirror) as m:
                rows = m.execute(
                    "select stable_id, local_filename from mirror_item where inode = ?", (inode,)
                ).fetchall()
            # Inode se po smazání souboru může recyklovat: bereme jen řádek se stejným jménem.
            stable_ids = [sid for sid, fname in rows if _nfc(fname) == name]
            if not stable_ids:
                continue
            known = True
            with _connect_ro(meta) as md:
                for sid in stable_ids:
                    row = md.execute("select cloud_id from stable_ids where stable_id = ?", (sid,)).fetchone()
                    cloud_id = _valid_id(row[0]) if row else None
                    if cloud_id:
                        return True, cloud_id
        except sqlite3.Error:
            continue
    return known, None


def lookup_mirror_id(path, drivefs_dir=DRIVEFS_DIR):
    """ID souboru ze synchronizované složky, nebo None."""
    return _mirror_lookup(path, drivefs_dir)[1]


def document_ref(path, reader=_xattr_reader, drivefs_dir=DRIVEFS_DIR):
    path = Path(path).expanduser()
    if not path.is_file():
        return {"path": str(path), "error": "soubor neexistuje"}
    resolved = str(path.resolve())
    drive_id = read_drive_id(path, reader)
    known = False
    if not drive_id:
        known, drive_id = _mirror_lookup(path, drivefs_dir)
    if drive_id:
        return {"path": resolved, "documentRef": f"https://drive.google.com/file/d/{drive_id}/view", "source": "drive"}
    return {"path": resolved, "documentRef": resolved, "source": "path",
            "reason": "pending" if known else "outside-drive"}


def main(argv):
    if not argv:
        print(__doc__, file=sys.stderr)
        return 2
    refs = [document_ref(a) for a in argv]
    print(json.dumps(refs, ensure_ascii=False, indent=2))
    return 1 if any("error" in r for r in refs) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
