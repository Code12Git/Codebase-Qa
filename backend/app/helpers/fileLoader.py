import os
import zipfile
import subprocess
from fastapi import UploadFile
from pathlib import Path
import uuid
import logging

logger = logging.getLogger(__name__)

UPLOAD_DIR = Path("data/uploads")
CODEBASE_DIR = Path("data/codebases")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
CODEBASE_DIR.mkdir(parents=True, exist_ok=True)


class FileLoader:

    async def save(self, file: UploadFile) -> str:
        if not file.filename:
            raise ValueError("File has no filename")

        ext = Path(file.filename).suffix
        file_id = f"{uuid.uuid4()}{ext}"
        file_path = UPLOAD_DIR / file_id

        try:
            content = await file.read()
            if not content:
                raise ValueError("File content is empty")

            with open(file_path, "wb") as f:
                f.write(content)

            logger.info(f"File saved: {file_path} ({len(content)} bytes)")
            return file_id

        except ValueError:
            raise
        except OSError as e:
            logger.error(f"IO error saving file {file_id}: {e}")
            if file_path.exists():
                file_path.unlink()
            raise OSError(f"Could not write file to disk: {e}")
        except Exception as e:
            logger.error(f"Unexpected error saving file {file_id}: {e}")
            if file_path.exists():
                file_path.unlink()
            raise


    def get_all_files(self):
        files = []
        for f in UPLOAD_DIR.iterdir():
            if f.is_file():
                stat = f.stat()
                files.append({
                    "filename": f.name,
                    "size": stat.st_size,
                    "uploaded_at": stat.st_mtime,
                })
        files.sort(key=lambda x: x["uploaded_at"], reverse=True)
        return files

    def get_file_content(self, filename: str) -> str:
        file_path = UPLOAD_DIR / filename

        if not file_path.exists():
            raise FileNotFoundError(f"File '{filename}' not found")

        if not file_path.resolve().parent == UPLOAD_DIR.resolve():
            raise ValueError("Invalid filename")

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except UnicodeDecodeError:
            raise ValueError("File is not a readable text file")
        except OSError as e:
            logger.error(f"Error reading file {filename}: {e}")
            raise OSError(f"Could not read file: {e}")

    # --- Codebase (zip / GitHub) ---

    def _codebase_path(self, codebase_id: str) -> Path:
        path = (CODEBASE_DIR / codebase_id).resolve()
        if CODEBASE_DIR.resolve() not in path.parents and path != CODEBASE_DIR.resolve():
            raise ValueError("Invalid codebase_id")
        return path

    async def save_zip(self, file: UploadFile) -> str:
        """Save uploaded zip and extract to data/codebases/<id>. Returns codebase_id."""
        if not file.filename or not file.filename.lower().endswith(".zip"):
            raise ValueError("File must be a .zip archive")

        codebase_id = str(uuid.uuid4())
        dest = CODEBASE_DIR / codebase_id
        dest.mkdir(parents=True, exist_ok=True)

        content = await file.read()
        if not content:
            raise ValueError("Zip file is empty")

        zip_path = dest / "upload.zip"
        zip_path.write_bytes(content)

        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(dest)
            zip_path.unlink()
        except zipfile.BadZipFile as e:
            if zip_path.exists():
                zip_path.unlink()
            raise ValueError(f"Invalid zip file: {e}") from e
        except Exception as e:
            logger.error("Zip extract error: %s", e)
            raise OSError(f"Could not extract zip: {e}") from e

        logger.info("Codebase extracted: %s", dest)
        return codebase_id

    def clone_github_repo(self, repo_url: str) -> str:
        """Clone a public GitHub repo to data/codebases/<id>. Returns codebase_id."""
        url = repo_url.strip()
        if not url:
            raise ValueError("Repository URL is required")
        if "github.com" not in url.lower():
            raise ValueError("Only GitHub repository URLs are supported")
        if url.startswith("git@"):
            url = url.replace(":", "/").replace("git@", "https://")
        if url.endswith(".git"):
            url = url[:-4]

        codebase_id = str(uuid.uuid4())
        dest = CODEBASE_DIR / codebase_id
        dest.mkdir(parents=True, exist_ok=True)

        try:
            subprocess.run(
                ["git", "clone", "--depth", "1", url, str(dest)],
                check=True,
                capture_output=True,
                text=True,
                timeout=120,
            )
        except subprocess.CalledProcessError as e:
            raise ValueError(f"Git clone failed: {e.stderr or e.stdout or str(e)}") from e
        except FileNotFoundError:
            raise ValueError("Git is not installed or not in PATH") from None
        except subprocess.TimeoutExpired:
            raise ValueError("Git clone timed out") from None

        logger.info("Repo cloned: %s -> %s", url, dest)
        return codebase_id

    def get_codebase_path(self, codebase_id: str) -> Path:
        path = self._codebase_path(codebase_id)
        if not path.exists():
            raise FileNotFoundError(f"Codebase '{codebase_id}' not found")
        return path

    def get_file_in_codebase(self, codebase_id: str, relative_path: str) -> str:
        """Read a file from a codebase by relative path (e.g. 'src/main.py')."""
        root = self.get_codebase_path(codebase_id)
        path = (root / relative_path).resolve()
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(f"File '{relative_path}' not found in codebase")
        if root.resolve() not in path.parents and path != root.resolve():
            raise ValueError("Invalid path outside codebase")
        return path.read_text(encoding="utf-8", errors="replace")

    def list_codebases(self) -> list[dict]:
        """List all codebases (zip or GitHub) with id and path."""
        result = []
        for p in CODEBASE_DIR.iterdir():
            if p.is_dir():
                result.append({
                    "codebase_id": p.name,
                    "path": str(p),
                })
        return result


file_loader = FileLoader()