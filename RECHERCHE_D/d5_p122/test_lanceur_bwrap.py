# -*- coding: utf-8 -*-
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import lanceur_bwrap as b

class TestsP122(unittest.TestCase):
    def test_command_has_network_and_filesystem_isolation_flags(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); script=root/"adapter.py"; script.write_text("pass",encoding="utf-8")
            work=root/"work"; work.mkdir()
            cmd=b.construire_commande_bwrap(script,work,"/usr/bin/python3","/usr/bin:/bin",bwrap="/usr/bin/bwrap")
            self.assertIn("--unshare-all",cmd); self.assertIn("--ro-bind",cmd); self.assertIn("--tmpfs",cmd)
            self.assertEqual(cmd[-3:],["--","/usr/bin/python3",str(script.resolve())])
    def test_missing_script_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaisesRegex(b.ErreurP122,"SCRIPT_SANDBOX"):
                b.construire_commande_bwrap(Path(d)/"missing.py",d,"/usr/bin/python3","/bin",bwrap="/usr/bin/bwrap")
    def test_relative_python_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"a.py"; p.write_text("pass"); w=Path(d)/"w"; w.mkdir()
            with self.assertRaisesRegex(b.ErreurP122,"ABSOLU"):
                b.construire_commande_bwrap(p,w,"python","/bin",bwrap="/usr/bin/bwrap")
    def test_missing_bwrap_fails_closed(self):
        with patch.object(b.platform,"system",return_value="Linux"), patch.object(b.shutil,"which",return_value=None):
            with self.assertRaisesRegex(b.ErreurP122,"BWRAP_ABSENT"): b.trouver_bwrap()
    def test_non_linux_fails_closed(self):
        with patch.object(b.platform,"system",return_value="Windows"):
            with self.assertRaisesRegex(b.ErreurP122,"LINUX_REQUIS"): b.trouver_bwrap()
    def test_capability_report_does_not_claim_missing_sandbox(self):
        with patch.object(b.platform,"system",return_value="Linux"), patch.object(b.shutil,"which",return_value=None):
            report=b.qualification_sandbox(); self.assertFalse(report["available"]); self.assertIsNone(report["backend"])

if __name__=="__main__": unittest.main(verbosity=2)
