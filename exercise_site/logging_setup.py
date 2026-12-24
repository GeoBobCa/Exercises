"""Configure development logs without placing them in the published website."""
from pathlib import Path
import sys
from loguru import logger


def configure_logging(root: Path) -> None:
    """Send concise progress to the console and rotating details to local files."""
    logger.remove()
    logger.add(sys.stderr, level="INFO", format="<level>{level}</level> | {message}")
    (root / "logs").mkdir(exist_ok=True)
    logger.add(root / "logs" / "site.log", rotation="1 MB", retention=3, encoding="utf-8", level="DEBUG")
