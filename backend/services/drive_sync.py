"""Google Drive Rulebook Sync Service (drive.readonly) with local seed fallback."""

from __future__ import annotations

import io
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
SEED_PATH = DATA_DIR / "rulebook_seed.json"
CACHE_PATH = DATA_DIR / "rulebook_cache.json"

SCOPES = ["https://www.googleapis.com/auth/drive.readonly"]


def get_cached_rulebook() -> dict[str, Any]:
    """Return cached Drive rulebook if present, otherwise return local seed."""
    if CACHE_PATH.exists():
        with open(CACHE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    with open(SEED_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _parse_docx_bytes(raw_bytes: bytes) -> dict[str, Any]:
    """Parse jyotish prompt data file.docx into structured 17-part rulebook."""
    from docx import Document

    doc = Document(io.BytesIO(raw_bytes))
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]

    parts: list[dict[str, Any]] = []
    current_part: dict[str, Any] | None = None
    part_pattern = re.compile(r"^भाग\s+(\d+)\s*[—–-]\s*(.+)$")

    for text in paragraphs:
        m = part_pattern.match(text)
        if m:
            if current_part:
                parts.append(current_part)
            current_part = {
                "part": int(m.group(1)),
                "title": m.group(2).strip(),
                "summary": "",
                "lines": [],
            }
        elif current_part is not None:
            current_part["lines"].append(text)

    if current_part:
        parts.append(current_part)

    for p in parts:
        p["summary"] = " ".join(p["lines"][:3])[:300]

    with open(SEED_PATH, "r", encoding="utf-8") as f:
        seed = json.load(f)

    return {
        "title": seed["title"],
        "subtitle": seed["subtitle"],
        "source": "google_drive",
        "synced_at": datetime.now(timezone.utc).isoformat(),
        "standards": seed["standards"],
        "parts": parts if len(parts) >= 17 else seed["parts"],
        "mandatory_disclaimer": seed["mandatory_disclaimer"],
        "part16_order": seed["part16_order"],
    }


def sync_from_drive() -> dict[str, Any]:
    """Fetch jyotish prompt data file.docx from Google Drive using read-only credentials."""
    sa_file = os.getenv("GOOGLE_DRIVE_SERVICE_ACCOUNT_FILE", "").strip()
    sa_json = os.getenv("GOOGLE_DRIVE_SERVICE_ACCOUNT_JSON", "").strip()
    file_id = os.getenv("GOOGLE_DRIVE_FILE_ID", "").strip()
    folder_id = os.getenv("GOOGLE_DRIVE_FOLDER_ID", "").strip()

    if not (sa_file or sa_json):
        rulebook = get_cached_rulebook()
        rulebook["sync_status"] = "fallback_seed_no_credentials"
        return rulebook

    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseDownload

    if sa_json:
        info = json.loads(sa_json)
        creds = service_account.Credentials.from_service_account_info(info, scopes=SCOPES)
    else:
        creds = service_account.Credentials.from_service_account_file(sa_file, scopes=SCOPES)

    service = build("drive", "v3", credentials=creds, cache_discovery=False)

    target_file_id = file_id
    if not target_file_id and folder_id:
        q = f"'{folder_id}' in parents and name contains 'jyotish' and trashed = false"
        res = service.files().list(q=q, fields="files(id, name)", pageSize=5).execute()
        files = res.get("files", [])
        if files:
            target_file_id = files[0]["id"]

    if not target_file_id:
        raise ValueError("GOOGLE_DRIVE_FILE_ID or matching file in GOOGLE_DRIVE_FOLDER_ID not found.")

    request = service.files().get_media(fileId=target_file_id)
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()

    parsed = _parse_docx_bytes(fh.getvalue())
    parsed["sync_status"] = "synced_from_drive"
    with open(CACHE_PATH, "w", encoding="utf-8") as f:
        json.dump(parsed, f, ensure_ascii=False, indent=2)
    return parsed
