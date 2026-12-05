"""Compare file contents with a trusted SHA-256 baseline."""
import argparse
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path


def hash_file(path):
    """Read in chunks so large files do not exhaust memory."""
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            digest.update(chunk)
    return digest.hexdigest()


def scan(root):
    """Collect relative paths and hashes; skip symbolic links."""
    if not root.is_dir() or root.is_symlink():
        raise ValueError('Choose an existing, non-symlink directory.')
    files = {}
    def fail(error):
        raise error
    for folder, dirs, names in os.walk(root, onerror=fail, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not (Path(folder) / d).is_symlink())
        for name in sorted(names):
            path = Path(folder) / name
            if not path.is_symlink() and path.is_file():
                files[path.relative_to(root).as_posix()] = hash_file(path)
    return files


def compare(baseline, current):
    """Classify changes without modifying monitored files."""
    return {
        'added': sorted(current.keys() - baseline.keys()),
        'deleted': sorted(baseline.keys() - current.keys()),
        'modified': sorted(p for p in baseline.keys() & current.keys()
                           if baseline[p] != current[p]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['init', 'check'])
    parser.add_argument('directory', type=Path)
    parser.add_argument('--baseline', type=Path, default=Path('baseline.json'))
    parser.add_argument('--report', type=Path, default=Path('reports/latest.json'))
    args = parser.parse_args()
    try:
        root = args.directory.resolve()
        for output in (args.baseline, args.report):
            if output.resolve().is_relative_to(root):
                raise ValueError('Keep baseline and report outside the monitored directory.')
        if args.baseline.resolve() == args.report.resolve():
            raise ValueError('Baseline and report must be different files.')
        if args.directory.is_symlink():
            raise ValueError('Monitored directory cannot be a symbolic link.')
        current = scan(root)
        timestamp = datetime.now(timezone.utc).isoformat()
        if args.mode == 'init':
            # Exclusive creation prevents accidental replacement of a trusted baseline.
            with args.baseline.open('x', encoding='utf-8') as stream:
                json.dump({'root': str(root), 'created': timestamp, 'files': current}, stream, indent=2)
            print(f'Baseline created: {len(current)} files.')
            return 0
        with args.baseline.open(encoding='utf-8') as stream:
            saved = json.load(stream)
        if saved['root'] != str(root):
            raise ValueError('Baseline belongs to a different directory.')
        changes = compare(saved['files'], current)
        report = {'checked': timestamp, 'root': str(root), **changes}
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2), encoding='utf-8')
        for category, paths in changes.items():
            print(f'{category.upper()}: {len(paths)}')
            for path in paths:
                print(f'  {path}')
        print(f'Report saved: {args.report}')
        return 1 if any(changes.values()) else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f'Error: {error}')
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
