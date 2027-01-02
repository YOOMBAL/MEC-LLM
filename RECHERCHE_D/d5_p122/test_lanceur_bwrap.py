# -*- coding: utf-8 -*-
import tempfile, unittest
from pathlib import Path
from unittest.mock import patch
import lanceur_bwrap as b

class TestsP122(unittest.TestCase):
    def _fixture(self, root):
        script=root/"repo"/"RECHERCHE_D"/"d5_p115"/"adapter.py"
        modules=root/"repo"/"V61_EXPERIMENTAL"/"modules"
        script.parent.mkdir(parents=True); modules.mkdir(parents=True)
        (script.parent/"adapter.py").write_text("pass",encoding="utf-8")
        work=root/"tmp"/"work"; work.mkdir(parents=True)
        return script,work
    def test_command_uses_private_tmpfs_root_not_host_root_bind(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d); script,work=self._fixture(root)
            cmd=b.construire_commande_bwrap(script,work,str(Path(__import__("sys").executable).resolve()),"/usr/bin:/bin",bwrap="/usr/bin/bwrap")
            self.assertIn("--unshare-all",cmd)
            self.assertIn("--tmpfs",cmd)
            self.assertEqual(cmd[cmd.index("--tmpfs")+1],"/")
            binds=[cmd[i+1:i+3] for i,x in enumerate(cmd) if x=="--ro-bind"]
            self.assertFalse(any(pair==["/","/"] for pair in binds))
            self.assertIn([str((root/"repo"/"V61_EXPERIMENTAL"/"modules").resolve()),str((root/"repo"/"V61_EXPERIMENTAL"/"modules").resolve())],binds)
            self.assertIn([str(work.resolve()),str(work.resolve())], [cmd[i+1:i+3] for i,x in enumerate(cmd) if x=="--bind"])
            self.assertEqual(cmd[-2:],[str(Path(__import__("sys").executable).resolve()),str(script.resolve())])
    def test_host_home_and_root_are_never_mounted(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);script,work=self._fixture(root)
            cmd=b.construire_commande_bwrap(script,work,str(Path(__import__("sys").executable).resolve()),"/bin",bwrap="/usr/bin/bwrap")
            mounts=[cmd[i+1] for i,x in enumerate(cmd) if x in {"--ro-bind","--bind"}]
            self.assertNotIn("/",mounts);self.assertNotIn("/home",mounts);self.assertNotIn("/root",mounts);self.assertNotIn("/mnt",mounts)
    def test_missing_script_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);work=p/"w";work.mkdir()
            with self.assertRaisesRegex(b.ErreurP122,"SCRIPT_SANDBOX"):b.construire_commande_bwrap(p/"missing.py",work,str(Path(__import__("sys").executable).resolve()),"/bin",bwrap="/usr/bin/bwrap")
    def test_missing_v61_modules_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);script=p/"repo"/"RECHERCHE_D"/"d5_p115"/"a.py";script.parent.mkdir(parents=True);script.write_text("pass")
            work=p/"w";work.mkdir()
            with self.assertRaisesRegex(b.ErreurP122,"MODULES_V61"):b.construire_commande_bwrap(script,work,str(Path(__import__("sys").executable).resolve()),"/bin",bwrap="/usr/bin/bwrap")
    def test_relative_python_refused(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);script,work=self._fixture(root)
            with self.assertRaisesRegex(b.ErreurP122,"ABSOLU"):b.construire_commande_bwrap(script,work,"python","/bin",bwrap="/usr/bin/bwrap")
    def test_missing_bwrap_fails_closed(self):
        with patch.object(b.platform,"system",return_value="Linux"),patch.object(b.shutil,"which",return_value=None):
            with self.assertRaisesRegex(b.ErreurP122,"BWRAP_ABSENT"):b.trouver_bwrap()
    def test_non_linux_fails_closed(self):
        with patch.object(b.platform,"system",return_value="Windows"):
            with self.assertRaisesRegex(b.ErreurP122,"LINUX_REQUIS"):b.trouver_bwrap()
    def test_capability_report_does_not_claim_execution(self):
        with patch.object(b.platform,"system",return_value="Linux"),patch.object(b.shutil,"which",return_value="/usr/bin/bwrap"):
            report=b.qualification_sandbox();self.assertTrue(report["available"]);self.assertFalse(report["execution_verified"]);self.assertFalse(report["host_root_exposed"])
if __name__=="__main__":unittest.main(verbosity=2)
