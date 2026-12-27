"""Secure file upload handling for evidence and challenge attachments."""
from __future__ import annotations

import os
import uuid
from pathlib import Path

from werkzeug.utils import secure_filename


class UploadError(Exception):
    """Raised with a learner-friendly message when an upload is rejected."""


def _allowed(filename: str, allowed: set[str]) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed


def save_upload(file_storage, upload_folder: str, allowed: set[str],
                max_bytes: int) -> tuple[str, str]:
    """Validate and store one upload.

    Returns (original_filename, stored_filename). Raises UploadError on failure.
    Security notes:
      * extension allow-list (no executables),
      * randomised stored name (no path traversal, no collisions),
      * size limit enforced here *and* by MAX_CONTENT_LENGTH,
      * files live outside the static folder and are served through a
        login-protected route.
    """
    if not file_storage or not file_storage.filename:
        raise UploadError("No file was selected.")

    original = secure_filename(file_storage.filename)
    if not original:
        raise UploadError("That file name is not supported. Please rename the file and try again.")
    if not _allowed(original, allowed):
        raise UploadError(
            "Unsupported file type. Allowed: " + ", ".join(sorted(allowed)) + "."
        )

    folder = Path(upload_folder)
    folder.mkdir(parents=True, exist_ok=True)

    stored = f"{uuid.uuid4().hex}_{original}"
    target = folder / stored
    file_storage.save(target)

    size = target.stat().st_size
    if size == 0:
        target.unlink(missing_ok=True)
        raise UploadError("The file appears to be empty.")
    if size > max_bytes:
        target.unlink(missing_ok=True)
        raise UploadError(
            f"File is too large ({size // 1024} KB). Maximum allowed is {max_bytes // (1024 * 1024)} MB."
        )

    return original, stored


def delete_upload(upload_folder: str, stored_name: str | None) -> None:
    if not stored_name:
        return
    path = Path(upload_folder) / os.path.basename(stored_name)
    if path.exists():
        path.unlink(missing_ok=True)
