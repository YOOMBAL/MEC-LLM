# -*- coding: utf-8 -*-
"""D5-P122 — sandbox Linux bubblewrap avec racine minimale, fail-closed.

Important : ne jamais exposer la racine hôte en lecture seule. Seuls le runtime
Python, les bibliothèques système nécessaires et les répertoires de code requis
sont montés en lecture seule ; le répertoire de travail est le seul bind RW.
"""
from __future__ import annotations
import os
import platform
import shutil
import sys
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

def _ajouter_repertoires_parents(args, target):
    """Crée les parents dans la racine tmpfs sans monter leur contenu hôte."""
    path = Path(target)
    parents = list(reversed(path.parents))
    for parent in parents:
        value = str(parent)
        if value != "/":
            args.extend(["--dir", value])

def _bind_ro(args, source, target=None):
    source = Path(source).resolve()
    if not source.exists():
        return
    target = str(target or source)
    _ajouter_repertoires_parents(args, target)
    args.extend(["--ro-bind", str(source), target])

def construire_commande_bwrap(script, workdir, python_executable, path_value, bwrap=None):
    """Construit une commande cloisonnée sans l'exécuter ni repli non isolé."""
    executable = bwrap or trouver_bwrap()
    script_path = Path(script).resolve()
    work_path = Path(workdir).resolve()
    python_path = Path(python_executable).resolve()
    if not script_path.is_file():
        raise ErreurP122("SCRIPT_SANDBOX_INTROUVABLE")
    if not work_path.is_dir():
        raise ErreurP122("WORKDIR_SANDBOX_INTROUVABLE")
    if not python_path.is_absolute() or not python_path.is_file():
        raise ErreurP122("PYTHON_EXECUTABLE_ABSOLU_EXISTANT_REQUIS")

    repo_root = script_path.parents[2]
    modules = repo_root / "V61_EXPERIMENTAL" / "modules"
    if not modules.is_dir():
        raise ErreurP122("MODULES_V61_SANDBOX_INTROUVABLE")
    code_dirs = [script_path.parent, modules]
    p115 = repo_root / "RECHERCHE_D" / "d5_p115"
    if p115.is_dir() and p115 not in code_dirs:
        code_dirs.append(p115)

    args = [executable, "--die-with-parent", "--new-session", "--unshare-all",
            "--tmpfs", "/"]
    # Bibliothèques et outils système non personnels. Pas de bind de /, /home,
    # /root, /mnt ou du workspace hôte.
    for system_dir in ("/usr", "/bin", "/lib", "/lib64"):
        if Path(system_dir).exists() and not Path(system_dir).is_symlink():
            _bind_ro(args, system_dir)
    # Le préfixe contient l'interpréteur et sa bibliothèque standard si Python
    # n'est pas installé sous /usr (ex. hostedtoolcache).
    prefix = Path(sys.prefix).resolve()
    if prefix.exists() and not any(prefix == Path(p).resolve() for p in ("/usr", "/bin", "/lib", "/lib64") if Path(p).exists()):
        if not any(Path(p).resolve() in prefix.parents for p in ("/usr", "/bin", "/lib", "/lib64") if Path(p).exists()):
            _bind_ro(args, prefix)

    args.extend(["--dev", "/dev", "--proc", "/proc", "--tmpfs", "/tmp"])
    for directory in code_dirs:
        _bind_ro(args, directory)
    _ajouter_repertoires_parents(args, str(work_path))
    args.extend(["--bind", str(work_path), str(work_path),
                 "--chdir", str(work_path), "--clearenv",
                 "--setenv", "PATH", path_value,
                 "--setenv", "PYTHONIOENCODING", "utf-8",
                 "--setenv", "PYTHONHASHSEED", "0",
                 "--setenv", "PYTHONDONTWRITEBYTECODE", "1",
                 "--", str(python_path), str(script_path)])
    return args

def qualification_sandbox():
    try:
        executable = trouver_bwrap()
    except ErreurP122 as exc:
        return {"available": False, "backend": None, "reason": str(exc),
                "host_root_exposed": False}
    return {"available": True, "backend": "bubblewrap", "executable": executable,
            "network_namespace_unshared": True, "root_is_tmpfs": True,
            "host_root_exposed": False, "host_home_exposed": False,
            "only_code_runtime_readonly": True,
            "workdir_only_writable_bind": True,
            "execution_verified": False}
