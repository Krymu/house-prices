from __future__ import annotations

import logging
from pathlib import Path
import zipfile

from kaggle.api.kaggle_api_extended import KaggleApi

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO, format="%(levelname)s:%(name)s:%(message)s")

def download_kaggle_competition(
    competition: str = "house-prices-advanced-regression-techniques",
    out_dir: str | Path = "data/raw",
    unzip: bool = True,
    force: bool = False,
) -> Path:
    
    """
    Download an entire Kaggle competition as a zip into out_dir,
    optionally unzip, and return the output directory.
    """

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    logger.info("Authenticating with Kaggle...")
    api = KaggleApi()
    api.authenticate()

    logger.info("Downloading competition '%s' to %s (force=%s)…", competition, out_path, force)
    # Downloads a single zip named "<competition>.zip" into out_path
    api.competition_download_files(
        competition, path=str(out_path), force=force, quiet=False
    )

    zip_path = out_path / f"{competition}.zip"
    if unzip and zip_path.exists():
        logger.info("Unzipping %s …", zip_path)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(out_path)
        zip_path.unlink(missing_ok=True)
        logger.info("Unzipped into %s", out_path)

    logger.info("Done.")
    return out_path   