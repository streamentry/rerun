"""Local-only workspace validation. A filesystem boundary is not a sandbox."""
from pathlib import Path
import json
import os


def private_root(path):
    root = Path(path).expanduser().resolve(strict=True)
    checkout = Path(__file__).resolve().parents[1]
    if root == checkout or checkout in root.parents or root in checkout.parents:
        raise ValueError('Workspace must be outside the checkout')
    if any((p / '.git').exists() for p in (root, *root.parents)):
        raise ValueError('Workspace must not be inside Git')
    if not root.is_dir() or root.stat().st_mode & 0o077:
        raise ValueError('Workspace must be a private directory (chmod 700)')
    marker = root / 'owner_config.json'
    if marker.is_symlink() or not marker.is_file():
        raise ValueError('Initialize workspace with python -m rerun init-workspace')
    return root


def location(root, name):
    base = Path(root).expanduser().resolve(strict=True)
    raw = Path(name)
    if raw.is_absolute():
        try:
            rel = raw.relative_to(base)
        except ValueError:
            try:
                rel = raw.relative_to(Path(root).expanduser())
            except ValueError:
                raise ValueError('Output must be in the workspace')
    else:
        rel = raw
    if any(part == '..' for part in rel.parts):
        raise ValueError('Unsafe workspace path')
    current = base
    for part in rel.parts:
        if part in ('', '.'):
            continue
        current = current / part
        if current.is_symlink():
            raise ValueError('Unsafe workspace path')
    resolved = (base / rel).resolve()
    if base not in resolved.parents:
        raise ValueError('Unsafe workspace path')
    return resolved


def write_new(path, value):
    # Never overwrite frozen input or evidence. Local owner controls access.
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, 'O_NOFOLLOW', 0)
    with os.fdopen(os.open(path, flags, 0o600), 'w', encoding='utf-8') as out:
        json.dump(value, out, indent=2, allow_nan=False)
        out.write('\n')
