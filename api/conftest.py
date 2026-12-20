import sys
from pathlib import Path

# Añade api/ al sys.path para que "from app..." funcione.
sys.path.insert(0, str(Path(__file__).parent))
