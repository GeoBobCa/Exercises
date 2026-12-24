"""Thin command interface: validate, generate, preview, or build the website."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys

# Direct script execution starts imports in scripts/, not the project root.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from loguru import logger
from exercise_site.generate import generate
from exercise_site.logging_setup import configure_logging
from exercise_site.watch import start_watcher


def main() -> int:
    """Orchestrate imported modules; keep domain rules outside the entry point."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['check', 'generate', 'serve', 'build'])
    parser.add_argument('--host', default='127.0.0.1', help='Preview host; use 0.0.0.0 for your local network.')
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    configure_logging(ROOT)
    try:
        generate(ROOT, check_only=args.command == 'check')
        if args.command in {'build', 'serve'}:
            executable = shutil.which('zensical')
            if executable is None:
                raise ValueError('Zensical not found. Run this command with uv run.')
            command = [executable, args.command]
            command += ['--clean'] if args.command == 'build' else ['--dev-addr', f'{args.host}:{args.port}']
            watcher = start_watcher(ROOT) if args.command == 'serve' else None
            try:
                return subprocess.run(command, cwd=ROOT, check=False).returncode
            finally:
                if watcher:
                    stop, thread = watcher
                    stop.set()
                    thread.join(timeout=2)
        return 0
    except (ValueError, OSError) as error:
        logger.error('{}', error)
        logger.opt(exception=True).debug('Build failure details')
        return 1
    except KeyboardInterrupt:
        logger.info('Preview stopped')
        return 130


if __name__ == '__main__':
    raise SystemExit(main())
