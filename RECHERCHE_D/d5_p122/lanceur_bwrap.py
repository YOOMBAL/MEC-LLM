# -*- coding: utf-8 -*-
"""D5-P122 — construction fail-closed d'une commande bubblewrap Linux."""
from __future__ import annotations
import platform
import shutil
from pathlib import Path

class ErreurP122(RuntimeError):
    """Le sandbox système requis n'est pas disponible."""

def trouver_bwrap():
    if platform.system() != "Linux":
        raise ErreurP122("SANDBOX_P122_LINUX_REQUIS")
    executable = shutil.which("bwrap")
    if not executable:
        raise ErreurP122("SANDBOX_P122_BWRAP_ABSENT")
    return executable

def construire_commande_bwrap(script, workdir, python_executable, path_value, bwrap=None):
    """Construit la commande sans l'exécuter et sans repli non isolé."""
    executable = bwrap or trouver_bwrap()
    script_path = str(Path(script).resolve())
    work_path = str(Path(workdir).resolve())
    if not Path(script_path).is_file():
        raise ErreurP122("SCRIPT_SANDBOX_INTROUVABLE")
    if not Path(work_path).is_dir():
        raise ErreurP122("WORKDIR_SANDBOX_INTROUVABLE")
    if not Path(python_executable).is_absolute():
        raise ErreurP122("PYTHON_EXECUTABLE_DOIT_ETRE_ABSOLU")
    return [
        executable, "--die-with-parent", "--new-session", "--unshare-all",
        "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
        "--tmpfs", "/tmp", "--bind", work_path, work_path,
        "--chdir", work_path, "--clearenv", "--setenv", "PATH", path_value,
        "--setenv", "PYTHONIOENCODING", "utf-8",
        "--setenv", "PYTHONHASHSEED", "0",
        "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
        "--", python_executable, script_path,
    ]

def qualification_sandbox():
    try:
        executable = trouver_bwrap()
    except ErreurP122 as exc:
        return {"available": False, "backend": None, "reason": str(exc)}
    return {"available": True, "backend": "bubblewrap", "executable": executable,
            "network_namespace_unshared": True, "root_read_only": True,
            "workdir_only_writable_bind": True}
