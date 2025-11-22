"""
Run the Support Intelligence System
Quick starter script
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from projects.support_intelligence.cli import main

if __name__ == "__main__":
    sys.exit(main())


