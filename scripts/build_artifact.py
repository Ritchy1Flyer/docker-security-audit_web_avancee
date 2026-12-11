"""Script de build multi-OS (Linux, Windows, macOS)."""

from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import zipfile

ROOT = Path(__file__).resolve().parent.parent
DIST_DIR = ROOT / "dist"
APP_DIR = ROOT / "app"


def build() -> None:
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Identifier la plateforme courante (Linux, Windows ou Darwin pour macOS)
    os_name = platform.system().lower()
    arch = (platform.machine() or "unknown").lower()
    py_ver = f"{platform.python_version_tuple()[0]}.{platform.python_version_tuple()[1]}"
    base_name = f"docker-security-audit-{os_name}-{arch}-py{py_ver}"

    # 2. Creer le manifeste JSON (preuve de l'OS qui a compile)
    manifest = {
        "project": "docker-security-audit",
        "os": platform.system(),
        "architecture": platform.machine(),
        "python_version": platform.python_version(),
        "path_separator": os.sep,
        "built_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    manifest_path = DIST_DIR / f"{base_name}-manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # 3. Empaqueter l'application dans une archive .zip
    archive_path = DIST_DIR / f"{base_name}.zip"
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for file_path in sorted(APP_DIR.rglob("*")):
            if file_path.is_file() and "__pycache__" not in file_path.parts:
                zf.write(file_path, arcname=file_path.relative_to(ROOT).as_posix())
        zf.write(ROOT / "requirements.txt", arcname="requirements.txt")
        zf.write(manifest_path, arcname="build-manifest.json")

    # 4. Calculer l'empreinte SHA-256 de l'archive
    checksum = hashlib.sha256(archive_path.read_bytes()).hexdigest()
    (DIST_DIR / f"{base_name}.sha256").write_text(
        f"{checksum}  {archive_path.name}\n", encoding="utf-8"
    )

    print(f"[BUILD OK] OS={platform.system()} ({arch}) | Python={platform.python_version()}")
    print(f"[BUILD OK] Artefact={archive_path.name} | SHA-256={checksum[:16]}...")


if __name__ == "__main__":
    build()
