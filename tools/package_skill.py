"""Package the portable skill and verify every file before replacing the archive."""
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents/skills/yuzuforge"


def main():
    output = ROOT / "build/yuzuforge.zip"
    output.parent.mkdir(exist_ok=True)
    files = {path.relative_to(SKILL.parent).as_posix(): path
             for path in sorted(SKILL.rglob("*"))
             if path.is_file() and "__pycache__" not in path.parts
             and path.suffix not in {".pyc", ".pyo"}}
    if "yuzuforge/SKILL.md" not in files:
        raise ValueError("Missing skill entry point")
    with TemporaryDirectory(dir=output.parent) as temp:
        archive = Path(temp) / output.name
        with ZipFile(archive, "x", ZIP_DEFLATED) as package:
            for name, path in files.items():
                package.write(path, name)
        with ZipFile(archive) as package:
            if package.namelist() != list(files):
                raise ValueError("Unexpected archive contents")
            for name, path in files.items():
                if package.read(name) != path.read_bytes():
                    raise ValueError(f"Archive mismatch for {name}")
        archive.replace(output)
    print(f"Verified {len(files)} files in {output}")


if __name__ == "__main__":
    main()
