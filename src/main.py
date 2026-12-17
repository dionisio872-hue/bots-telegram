"""Ponto de entrada: sobe os bots configurados.

Uso:
    cp .env.example .env  (e preencha FORA de qualquer arquivo versionado)
    set -a; source .env; set +a
    python3 src/main.py                 # os dois bots
    python3 src/main.py los_hombres     # só um
"""
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from bots.config import ORGS  # noqa: E402
from bots.service import run_all  # noqa: E402

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
    orgs = sys.argv[1:] or list(ORGS)
    unknown = [o for o in orgs if o not in ORGS]
    if unknown:
        raise SystemExit(f"Organizações desconhecidas: {unknown} (válidas: {list(ORGS)})")
    run_all(orgs)
