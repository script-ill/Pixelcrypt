"""Logging setup: colored console + rotating file handler."""
import logging
import logging.handlers
import sys
from pathlib import Path

_FORMAT = "%(asctime)s │ %(levelname)-7s │ %(name)s │ %(message)s"


def setup_logging(verbose: bool = False, logfile: str = "") -> logging.Logger:
    root = logging.getLogger("pixelcrypt")
    root.setLevel(logging.DEBUG if verbose else logging.INFO)
    root.handlers.clear()

    sh = logging.StreamHandler(sys.stderr)
    sh.setFormatter(logging.Formatter(_FORMAT, datefmt="%H:%M:%S"))
    sh.setLevel(logging.DEBUG if verbose else logging.INFO)
    root.addHandler(sh)

    if logfile:
        Path(logfile).parent.mkdir(parents=True, exist_ok=True)
        fh = logging.handlers.RotatingFileHandler(
            logfile, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
        fh.setFormatter(logging.Formatter(_FORMAT))
        fh.setLevel(logging.DEBUG)
        root.addHandler(fh)

    return root