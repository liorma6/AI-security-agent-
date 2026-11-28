"""Deployment includes allowlisted inference assets and rejects changed research artifacts."""

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location(
    "phishguard_prepare_vercel", Path(__file__).resolve().parents[1] / "scripts/prepare_vercel.py"
)
PACKAGER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PACKAGER)
MODEL_FILES, prepare = PACKAGER.MODEL_FILES, PACKAGER.prepare
BUILD_SPEC = importlib.util.spec_from_file_location(
    "phishguard_build_models", Path(__file__).resolve().parents[1] / "deploy/vercel/build_models.py"
)
BUILD = importlib.util.module_from_spec(BUILD_SPEC)
BUILD_SPEC.loader.exec_module(BUILD)


@pytest.fixture
def repository(tmp_path, monkeypatch):
    def write(name, payload):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)

    frozen = {}
    for directory, names in MODEL_FILES.items():
        for name in names:
            relative = f"{directory}/{name}"
            write(relative, b"fixture")
            frozen[relative] = {"bytes": 7, "sha256": hashlib.sha256(b"fixture").hexdigest()}
    write(
        "data/manifests/final-evaluation-freeze-v1.json",
        json.dumps({"code_and_references": {}, "preserved_inputs": frozen}).encode(),
    )
    write("src/phishguard/__init__.py", b'__version__ = "0.9.0"\n')
    write(
        "src/phishguard/pretrained/source.json",
        json.dumps(
            {"revision": "a" * 40, "files": {"model.safetensors": {"bytes": 1, "sha256": "b" * 64}}}
        ).encode(),
    )
    for name in (
        "app.py",
        "pyproject.toml",
        "uv.lock",
        "vercel.json",
        ".python-version",
        ".vercelignore",
        "build_models.py",
    ):
        write(
            "deploy/vercel/" + name,
            b'{"framework":"fastapi"}' if name == "vercel.json" else b"fixture",
        )
    for name in ("data/raw/private-email.txt", ".env", "models/baseline-v2/training-report.json"):
        write(name, b"PRIVATE_SENTINEL")

    def git(args, **kwargs):
        if args[1] == "show":
            return b'__version__ = "0.9.0"\n'
        return "" if args[1] == "status" else "a" * 40

    monkeypatch.setattr(PACKAGER.subprocess, "check_output", git)
    return tmp_path


def test_package_omits_private_and_training_files(repository):
    output = repository / "dist/vercel"
    prepare(repository, output)
    files = [p for p in output.rglob("*") if p.is_file()]
    assert all(b"PRIVATE_SENTINEL" not in p.read_bytes() for p in files)
    assert not (output / "data/raw").exists()
    assert not (output / "models/pretrained").exists()  # Downloaded only by the build step.
    manifest = json.loads((output / "deployment-manifest.json").read_text())
    assert "models/baseline-v2/model.json" in manifest["included_files"]
    assert len(manifest["public_model_files"]) == 1


def test_changed_model_rejected_before_creating_output(repository):
    (repository / "models/baseline-v2/model.json").write_bytes(b"changed")
    output = repository / "dist/vercel"
    with pytest.raises(ValueError, match="Preserved artifact differs"):
        prepare(repository, output)
    assert not output.exists()


def test_refuses_existing_or_external_destination(repository):
    output = repository / "dist/keep"
    output.mkdir(parents=True)
    marker = output / "keep.txt"
    marker.write_text("preserve")
    with pytest.raises(ValueError, match="already exists"):
        prepare(repository, output)
    assert marker.read_text() == "preserve"
    with pytest.raises(ValueError, match="inside"):
        prepare(repository, repository / "outside-dist")


def test_build_accepts_cli_json_formatting_only(repository):
    output = repository / "dist/vercel"
    prepare(repository, output)
    files = json.loads((output / "deployment-manifest.json").read_text())["included_files"]
    (output / "vercel.json").write_text('{\n  "framework": "fastapi"\n}\n')
    BUILD.verify_files(output, files)
    (output / "vercel.json").write_text('{"framework":"fastapi","name":"phishguard","version":2}')
    BUILD.verify_files(output, files)
    (output / "vercel.json").write_text('{"framework":"fastapi","version":3}')
    with pytest.raises(ValueError, match="configuration_mismatch"):
        BUILD.verify_files(output, files)
    (output / "vercel.json").write_text('{"framework":"other"}')
    with pytest.raises(ValueError, match="configuration_mismatch"):
        BUILD.verify_files(output, files)


def test_build_rejects_changed_model_and_source(repository):
    output = repository / "dist/vercel"
    prepare(repository, output)
    files = json.loads((output / "deployment-manifest.json").read_text())["included_files"]
    for name in ("models/baseline-v2/model.json", "src/phishguard/__init__.py"):
        path = output / name
        original = path.read_bytes()
        path.write_bytes(b"x" * len(original))
        with pytest.raises(ValueError, match="digest_mismatch"):
            BUILD.verify_files(output, files)
        path.write_bytes(original)


def test_build_rejects_manifest_path_escape(repository):
    with pytest.raises(ValueError, match="file_missing"):
        BUILD.verify_files(repository / "dist", {"../.env": {"bytes": 16, "sha256": "unused"}})
