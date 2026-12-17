# pixelcrypt/__main__.py
"""python -m pixelcrypt → CLI."""
import sys

from pixelcrypt.cli.parser import main

sys.exit(main())