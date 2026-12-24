"""Regenerate pages when YAML inputs change during a local preview session."""
from pathlib import Path
from threading import Event, Thread
from loguru import logger
from exercise_site.generate import generate


def fingerprint(root: Path) -> tuple:
    """Capture input contents so edits are detected even with coarse file timestamps."""
    return tuple((str(path), path.read_bytes()) for path in sorted((root / 'data').glob('*.yaml')))


def watch_data(root: Path, stop: Event) -> None:
    """Watch input changes and keep the last good output after a validation failure."""
    previous = fingerprint(root)
    while not stop.wait(0.7):
        try:
            current = fingerprint(root)
            if current != previous:
                previous = current
                logger.info('YAML changed; refreshing generated pages')
                generate(root)
        except (ValueError, OSError) as error:
            logger.error('Preview is keeping its previous pages: {}', error)


def start_watcher(root: Path) -> tuple[Event, Thread]:
    """Start a daemon watcher and return handles for orderly shutdown."""
    stop = Event()
    thread = Thread(target=watch_data, args=(root, stop), daemon=True, name='yaml-preview')
    thread.start()
    return stop, thread
