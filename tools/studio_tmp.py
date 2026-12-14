"""Temp folders that work everywhere, including inside low-integrity Windows sandboxes.

tempfile.mkdtemp() creates folders with a protected owner-only ACL that does NOT inherit the sandbox's "Low" integrity label,
so even the creating process is denied inside them there. os.makedirs() inside the studio tree inherits the label and works.
Use:  from studio_tmp import make_tmp, drop_tmp
"""
import os, shutil, uuid

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".tmp")

def make_tmp(prefix="t_"):
    path = os.path.abspath(os.path.join(BASE, prefix + uuid.uuid4().hex[:10]))
    os.makedirs(path, exist_ok=True)
    return path

def drop_tmp(path):
    shutil.rmtree(path, ignore_errors=True)
