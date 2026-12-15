"""Testy převodu souboru na doklad (Drive odkaz nebo cesta). Spusť: python3 -m unittest -v"""
import os
import sqlite3
import tempfile
import unicodedata
import unittest
from pathlib import Path

from drive_link import document_ref, lookup_mirror_id, read_drive_id


def _reader(value):
    return lambda _path: value


def _missing_cli(_path):
    raise FileNotFoundError("xattr")


def _make_drivefs(root, account, rows):
    """Minimální kopie databází Drive for desktop: rows = [(inode, filename, cloud_id | None)]."""
    acc = Path(root) / account
    acc.mkdir(parents=True)
    m = sqlite3.connect(acc / "mirror_sqlite.db")
    m.execute("create table mirror_item (stable_id integer, inode integer, local_filename text)")
    md = sqlite3.connect(acc / "mirror_metadata_sqlite.db")
    md.execute("create table stable_ids (stable_id integer primary key, cloud_id text)")
    for sid, (inode, name, cloud_id) in enumerate(rows, start=1):
        m.execute("insert into mirror_item values (?, ?, ?)", (sid, inode, name))
        md.execute("insert into stable_ids values (?, ?)", (sid, cloud_id))
    m.commit(); md.commit(); m.close(); md.close()


class DriveLinkTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.file = self.dir / "vyúčtování.pdf"
        self.file.write_bytes(b"%PDF")
        self.inode = os.stat(self.file).st_ino
        self.nodrivefs = self.dir / "zadny-drivefs"

    def tearDown(self):
        self.tmp.cleanup()

    def ref(self, reader=_reader(None), drivefs=None):
        return document_ref(self.file, reader=reader, drivefs_dir=drivefs or self.nodrivefs)

    def test_atribut_dava_drive_odkaz(self):
        ref = self.ref(reader=_reader("1AbC_d-9"))
        self.assertEqual(ref["documentRef"], "https://drive.google.com/file/d/1AbC_d-9/view")
        self.assertEqual(ref["source"], "drive")

    def test_bez_atributu_a_databaze_zustane_absolutni_cesta(self):
        ref = self.ref()
        self.assertEqual(ref["documentRef"], str(self.file.resolve()))
        self.assertEqual(ref["source"], "path")

    def test_bile_znaky_se_orezou(self):
        self.assertEqual(read_drive_id(self.file, reader=_reader("abc\n")), "abc")

    def test_nesmyslne_id_se_ignoruje(self):
        for bad in ("", "  ", "a/b", "a b"):
            self.assertIsNone(read_drive_id(self.file, reader=_reader(bad)), bad)

    def test_chybejici_soubor_hlasi_chybu(self):
        ref = document_ref(self.dir / "neni.pdf", reader=_reader("x"), drivefs_dir=self.nodrivefs)
        self.assertIn("error", ref)
        self.assertNotIn("documentRef", ref)

    def test_bez_xattr_cli_zustane_cesta(self):
        self.assertEqual(self.ref(reader=_missing_cli)["source"], "path")

    def test_synchronizovana_slozka_dava_odkaz_z_databaze(self):
        drivefs = self.dir / "DriveFS"
        _make_drivefs(drivefs, "111", [(1, "jiny.pdf", "1Jiny")])
        _make_drivefs(drivefs, "222", [(self.inode, "vyúčtování.pdf", "1Spravne")])
        ref = self.ref(drivefs=drivefs)
        self.assertEqual(ref["documentRef"], "https://drive.google.com/file/d/1Spravne/view")
        self.assertEqual(ref["source"], "drive")

    def test_diakritika_v_nfd_se_shoduje(self):
        drivefs = self.dir / "DriveFS"
        _make_drivefs(drivefs, "1", [(self.inode, unicodedata.normalize("NFD", "vyúčtování.pdf"), "1Nfd")])
        self.assertEqual(lookup_mirror_id(self.file, drivefs), "1Nfd")

    def test_inode_s_jinym_jmenem_se_nepouzije(self):
        drivefs = self.dir / "DriveFS"
        _make_drivefs(drivefs, "1", [(self.inode, "uplne-jiny.pdf", "1Cizi")])
        self.assertIsNone(lookup_mirror_id(self.file, drivefs))

    def test_soubor_cekajici_na_nahrani_zustane_cesta_s_duvodem(self):
        drivefs = self.dir / "DriveFS"
        _make_drivefs(drivefs, "1", [(self.inode, "vyúčtování.pdf", None)])
        ref = self.ref(drivefs=drivefs)
        self.assertEqual(ref["source"], "path")
        self.assertEqual(ref["reason"], "pending")

    def test_poskozena_databaze_zustane_cesta(self):
        acc = self.dir / "DriveFS" / "1"
        acc.mkdir(parents=True)
        (acc / "mirror_sqlite.db").write_bytes(b"neni sqlite")
        (acc / "mirror_metadata_sqlite.db").write_bytes(b"neni sqlite")
        self.assertEqual(self.ref(drivefs=self.dir / "DriveFS")["source"], "path")


if __name__ == "__main__":
    unittest.main()
