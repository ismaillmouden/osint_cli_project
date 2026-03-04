import subprocess
from pathlib import Path
from typing import Dict, Any
import structlog
from PIL import Image
import imagehash
import json

logger = structlog.get_logger()

class MediaForensics:
    def __init__(self):
        self.logger = logger.bind(module="media_forensics")

    def extract_exif(self, image_path: Path) -> Dict[str, Any]:
        try:
            result = subprocess.run(
                ["exiftool", "-j", str(image_path)],
                capture_output=True, text=True, check=True, timeout=10
            )
            data = json.loads(result.stdout)
            return data[0] if data else {}
        except Exception as e:
            self.logger.warning("EXIF failed", error=str(e))
            return {"error": str(e)}

    def compute_perceptual_hash(self, image_path: Path) -> str:
        try:
            with Image.open(image_path) as img:
                return str(imagehash.phash(img))
        except Exception as e:
            self.logger.error("pHash failed", error=str(e))
            return "ERROR"

    def analyze(self, image_path: Path) -> Dict[str, Any]:
        if not image_path.exists():
            raise FileNotFoundError(str(image_path))
        exif = self.extract_exif(image_path)
        phash = self.compute_perceptual_hash(image_path)
        return {
            "file": str(image_path),
            "perceptual_hash": phash,
            "exif": exif,
            "analysis": {
                "has_exif": bool(exif and "error" not in exif),
                "possible_reuse": "Compare pHash manually for duplicates",
                "timestamp": exif.get("CreateDate") or "Unknown"
            }
        }