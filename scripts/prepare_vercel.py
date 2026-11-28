"""Build an allowlisted CLI upload directory without raw mail or research results."""

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODEL_FILES = {
    "models/baseline-v2": ("model.json", "manifest.json"),
    "models/finetuned-v1": (
        "model.safetensors",
        "config.json",
        "vocab.txt",
        "manifest.json",
        "selection.json",
    ),
    "models/defended-v1": (
        "model.safetensors",
        "config.json",
        "vocab.txt",
        "manifest.json",
        "selection.json",
    ),
    "artifacts/pretrained-real-selection-v1": (
        "manifest.json",
        "selection.json",
        "validation-report.json",
    ),
    "data/manifests": (
        "finetuned-v1-selection.json",
        "defended-v1-selection.json",
        "pretrained-real-selection-v1.json",
    ),
}


def fingerprint(path):
    with path.open("rb") as stream:
        hashed = hashlib.file_digest(stream, "sha256").hexdigest()
    result = {"bytes": path.stat().st_size, "sha256": hashed}
    if path.name == "vercel.json":
        # Vercel rewrites this JSON's whitespace during upload.
        canonical = json.dumps(json.loads(path.read_text()), sort_keys=True, separators=(",", ":"))
        result["canonical_json_sha256"] = hashlib.sha256(canonical.encode()).hexdigest()
    return result


def prepare(root, output):
    root, output = root.resolve(), output.resolve()
    if not output.is_relative_to(root / "dist") or output == root / "dist":
        raise ValueError("Choose a new directory inside the repository's dist directory.")
    if output.exists():
        raise ValueError("Output already exists; choose another directory to preserve it.")
    freeze = json.loads((root / "data/manifests/final-evaluation-freeze-v1.json").read_text())
    frozen = {
        **freeze["code_and_references"],
        **{name: value["sha256"] for name, value in freeze["preserved_inputs"].items()},
    }
    # The post-evaluation release bumped only package metadata to 0.9.0.
    # Check that file against the current commit; keep inference code freeze-bound.
    metadata_path = "src/phishguard/__init__.py"
    frozen[metadata_path] = hashlib.sha256(
        subprocess.check_output(["git", "show", "HEAD:" + metadata_path], cwd=root)
    ).hexdigest()
    include = [f"{folder}/{name}" for folder, names in MODEL_FILES.items() for name in names]
    for name in include:
        if fingerprint(root / name)["sha256"] != frozen[name]:
            raise ValueError("Preserved artifact differs from the final freeze: " + name)
    for path in (root / "src/phishguard").rglob("*"):
        if path.is_file() and path.suffix in {".py", ".json", ".html", ".css", ".js"}:
            name = path.relative_to(root).as_posix()
            if name in frozen and fingerprint(path)["sha256"] != frozen[name]:
                raise ValueError("Preserved research code differs from the final freeze: " + name)
            include.append(name)
    configuration = root / "deploy/vercel"
    configs = [
        "app.py",
        "pyproject.toml",
        "uv.lock",
        "vercel.json",
        ".python-version",
        ".vercelignore",
        "build_models.py",
    ]
    for name in configs:
        if not (configuration / name).is_file():
            raise ValueError("Missing deployment configuration: " + name)
    output.mkdir(parents=True)
    for name in include:
        target = output / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(root / name, target)
    for name in configs:
        shutil.copyfile(configuration / name, output / name)
    source = json.loads((root / "src/phishguard/pretrained/source.json").read_text())
    public_directory = "models/pretrained/dima806-" + source["revision"][:8]
    public_files = {f"{public_directory}/{name}": meta for name, meta in source["files"].items()}
    manifest = {
        "version": "1.0",
        "source_commit": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=root, text=True
        ).strip(),
        "source_worktree_dirty": bool(
            subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True).strip()
        ),
        "policy": "No training or threshold changes; public model download is build-time only.",
        "package_metadata_policy": "The post-evaluation package version is checked against HEAD; "
        "existing inference code and model artifacts are checked against the final freeze.",
        "included_files": {name: fingerprint(output / name) for name in sorted(include + configs)},
        "public_model_files": public_files,
    }
    (output / "deployment-manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    size = sum(p.stat().st_size for p in output.rglob("*") if p.is_file())
    if size >= 100_000_000:
        raise ValueError("Upload exceeds the Vercel Hobby source limit.")
    print(
        json.dumps(
            {
                "output": str(output),
                "upload_bytes": size,
                "public_model_build_bytes": sum(m["bytes"] for m in public_files.values()),
                "models": 4,
                "raw_mail_included": False,
            }
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist/vercel")
    args = parser.parse_args()
    prepare(ROOT, args.output)
