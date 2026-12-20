import sys
from pathlib import Path

# Añade la raíz del repo al sys.path para que "from api.app..." funcione.
sys.path.insert(0, str(Path(__file__).parent))
