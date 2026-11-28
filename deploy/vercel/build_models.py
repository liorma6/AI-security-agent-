"""Fetch the pinned public model during build, never during an inference request."""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))


def verify_files(root, files):
    for name, metadata in files.items():
        path = (root / name).resolve()
        if not path.is_relative_to(root.resolve()) or not path.is_file():
            raise ValueError("deployment_file_missing")
        if path.stat().st_size != metadata["bytes"]:
            raise ValueError("deployment_file_size_mismatch")
        with path.open("rb") as stream:
            hashed = hashlib.file_digest(stream, "sha256").hexdigest()
        if hashed != metadata["sha256"]:
            raise ValueError("deployment_file_digest_mismatch")


def main():
    from phishguard.pretrained.source import DEFAULT_MODEL, download_source

    manifest = json.loads((ROOT / "deployment-manifest.json").read_text(encoding="utf-8"))
    verify_files(ROOT, manifest["included_files"])
    download_source(ROOT / DEFAULT_MODEL)
    verify_files(ROOT, manifest["public_model_files"])
    print("Deployment assets verified: preserved local artifacts and pinned public model.")


if __name__ == "__main__":
    main()
