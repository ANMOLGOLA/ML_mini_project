"""Normalized 5-Table SQLite Audit & Biometric Persistence Layer.

Tables:
    1. Account        - Customer bank account metadata
    2. SignatureRef   - Encrypted 128-d Siamese signature embeddings (no plaintext images)
    3. Check          - Submitted cheque records with SHA-256 image_hash
    4. ExtractedField - Per-field OCR & detector results (7 CTS-2010 fields)
    5. AuditResult    - Risk score, branch scores, JSON reasons, and append-only reviewer_decision

Enforces foreign keys, UUID primary keys, WAL mode, and SQLite append-only triggers.
"""

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

from backend.security import decrypt_embedding, encrypt_embedding, sha256_bytes

DEFAULT_DB_PATH = Path("reports/audit_history.db")


def _connect(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn


def init_database(db_path: Path = DEFAULT_DB_PATH) -> None:
    """Initializes all 5 normalized tables, indexes, and append-only immutability triggers."""
    with _connect(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS Account (
                account_id TEXT PRIMARY KEY,
                holder_name TEXT NOT NULL,
                bank_code TEXT NOT NULL DEFAULT 'CTS_INDIA',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS SignatureRef (
                ref_id TEXT PRIMARY KEY,
                account_id TEXT NOT NULL,
                embedding_enc BLOB NOT NULL,
                embedding_sha256 TEXT NOT NULL,
                enrolled_by TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (account_id) REFERENCES Account(account_id) ON DELETE RESTRICT
            );

            CREATE TABLE IF NOT EXISTS "Check" (
                check_id TEXT PRIMARY KEY,
                account_id TEXT,
                layout_used TEXT NOT NULL,
                image_hash TEXT NOT NULL,
                expected_payee TEXT,
                expected_amount REAL,
                submitted_by TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (account_id) REFERENCES Account(account_id) ON DELETE RESTRICT
            );

            CREATE TABLE IF NOT EXISTS ExtractedField (
                field_id TEXT PRIMARY KEY,
                check_id TEXT NOT NULL,
                field_name TEXT NOT NULL,
                raw_text TEXT,
                normalized_val TEXT,
                confidence REAL,
                bbox_json TEXT,
                FOREIGN KEY (check_id) REFERENCES "Check"(check_id) ON DELETE RESTRICT
            );

            CREATE TABLE IF NOT EXISTS AuditResult (
                audit_id TEXT PRIMARY KEY,
                check_id TEXT NOT NULL UNIQUE,
                risk_score INTEGER NOT NULL,
                risk_level TEXT NOT NULL,
                amount_score REAL NOT NULL DEFAULT 0.0,
                payee_score REAL NOT NULL DEFAULT 0.0,
                sig_score REAL NOT NULL DEFAULT 0.0,
                tamper_score REAL NOT NULL DEFAULT 0.0,
                reasons_json TEXT NOT NULL,
                missing_checks_json TEXT NOT NULL,
                heatmap_path TEXT,
                report_path TEXT,
                reviewer_decision TEXT CHECK (reviewer_decision IN ('approve', 'reject', 'hold') OR reviewer_decision IS NULL),
                reviewer_notes TEXT,
                reviewed_by TEXT,
                reviewed_at TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (check_id) REFERENCES "Check"(check_id) ON DELETE RESTRICT
            );

            CREATE INDEX IF NOT EXISTS idx_sigref_account ON SignatureRef(account_id, created_at DESC);
            CREATE INDEX IF NOT EXISTS idx_check_created ON "Check"(created_at DESC);
            CREATE INDEX IF NOT EXISTS idx_field_check ON ExtractedField(check_id);
            CREATE INDEX IF NOT EXISTS idx_audit_risk ON AuditResult(risk_level, created_at DESC);

            -- Append-only immutability enforcement triggers
            CREATE TRIGGER IF NOT EXISTS trg_check_no_delete
            BEFORE DELETE ON "Check"
            BEGIN
                SELECT RAISE(ABORT, 'Append-only violation: Check records cannot be deleted.');
            END;

            CREATE TRIGGER IF NOT EXISTS trg_check_no_update
            BEFORE UPDATE ON "Check"
            BEGIN
                SELECT RAISE(ABORT, 'Append-only violation: Check records are immutable.');
            END;

            CREATE TRIGGER IF NOT EXISTS trg_field_no_delete
            BEFORE DELETE ON ExtractedField
            BEGIN
                SELECT RAISE(ABORT, 'Append-only violation: ExtractedField records cannot be deleted.');
            END;

            CREATE TRIGGER IF NOT EXISTS trg_field_no_update
            BEFORE UPDATE ON ExtractedField
            BEGIN
                SELECT RAISE(ABORT, 'Append-only violation: ExtractedField records are immutable.');
            END;

            CREATE TRIGGER IF NOT EXISTS trg_audit_no_delete
            BEFORE DELETE ON AuditResult
            BEGIN
                SELECT RAISE(ABORT, 'Append-only violation: AuditResult records cannot be deleted.');
            END;

            DROP TRIGGER IF EXISTS trg_audit_immutable_core;
            CREATE TRIGGER trg_audit_immutable_core
            BEFORE UPDATE ON AuditResult
            BEGIN
                SELECT CASE
                    WHEN OLD.reviewer_decision IS NOT NULL AND OLD.reviewer_decision != 'hold' THEN
                        RAISE(ABORT, 'Append-only violation: reviewer_decision is already finalized.')
                    WHEN OLD.reviewer_decision = 'hold' AND NEW.reviewer_decision NOT IN ('approve', 'reject') THEN
                        RAISE(ABORT, 'Append-only violation: held check can only transition to approve or reject.')
                    WHEN NEW.audit_id != OLD.audit_id
                      OR NEW.check_id != OLD.check_id
                      OR NEW.risk_score != OLD.risk_score
                      OR NEW.risk_level != OLD.risk_level
                      OR NEW.reasons_json != OLD.reasons_json
                      OR NEW.created_at != OLD.created_at THEN
                        RAISE(ABORT, 'Append-only violation: core AuditResult fields are immutable.')
                END;
            END;
            """
        )
        conn.commit()
        # Safe migration for existing DBs missing reviewer_notes or CBS Account metadata columns
        cols = {r["name"] for r in conn.execute("PRAGMA table_info(AuditResult)").fetchall()}
        if "reviewer_notes" not in cols:
            conn.execute("ALTER TABLE AuditResult ADD COLUMN reviewer_notes TEXT;")

        acc_cols = {r["name"] for r in conn.execute("PRAGMA table_info(Account)").fetchall()}
        acc_migrations = {
            "branch_name": "TEXT NOT NULL DEFAULT 'New Delhi Main (00691)'",
            "ifsc_code": "TEXT NOT NULL DEFAULT 'SBIN0000691'",
            "account_type": "TEXT NOT NULL DEFAULT 'Savings'",
            "account_status": "TEXT NOT NULL DEFAULT 'ACTIVE'",
            "specimen_preview": "TEXT NOT NULL DEFAULT ''",
        }
        for col_name, col_def in acc_migrations.items():
            if col_name not in acc_cols:
                conn.execute(f"ALTER TABLE Account ADD COLUMN {col_name} {col_def};")
        conn.commit()


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def upsert_account(
    account_id: str,
    holder_name: str,
    bank_code: str = "CTS_INDIA",
    branch_name: str = "New Delhi Main (00691)",
    ifsc_code: str = "SBIN0000691",
    account_type: str = "Savings",
    account_status: str = "ACTIVE",
    specimen_preview: str = "",
    db_path: Path = DEFAULT_DB_PATH,
) -> str:
    """Ensures an Account exists (updating CBS metadata if re-enrolled) and returns account_id."""
    init_database(db_path)
    with _connect(db_path) as conn:
        existing = conn.execute(
            "SELECT account_id FROM Account WHERE account_id = ?", (account_id,)
        ).fetchone()
        if not existing:
            conn.execute(
                """
                INSERT INTO Account (
                    account_id, holder_name, bank_code, branch_name,
                    ifsc_code, account_type, account_status, specimen_preview, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    account_id,
                    holder_name,
                    bank_code,
                    branch_name,
                    ifsc_code,
                    account_type,
                    account_status,
                    specimen_preview,
                    _utc_now(),
                ),
            )
        else:
            conn.execute(
                """
                UPDATE Account
                SET holder_name = ?,
                    bank_code = ?,
                    branch_name = ?,
                    ifsc_code = ?,
                    account_type = ?,
                    account_status = ?,
                    specimen_preview = CASE WHEN ? != '' THEN ? ELSE specimen_preview END
                WHERE account_id = ?
                """,
                (
                    holder_name,
                    bank_code,
                    branch_name,
                    ifsc_code,
                    account_type,
                    account_status,
                    specimen_preview,
                    specimen_preview,
                    account_id,
                ),
            )
        conn.commit()
    return account_id


def enroll_signature_reference(
    account_id: str,
    holder_name: str,
    embedding: np.ndarray,
    enrolled_by: str = "admin",
    bank_code: str = "CTS_INDIA",
    branch_name: str = "New Delhi Main (00691)",
    ifsc_code: str = "SBIN0000691",
    account_type: str = "Savings",
    account_status: str = "ACTIVE",
    specimen_preview: str = "",
    db_path: Path = DEFAULT_DB_PATH,
) -> Dict[str, Any]:
    """Stores an encrypted 128-d signature embedding in SignatureRef plus CBS account profile."""
    init_database(db_path)
    upsert_account(
        account_id=account_id,
        holder_name=holder_name,
        bank_code=bank_code,
        branch_name=branch_name,
        ifsc_code=ifsc_code,
        account_type=account_type,
        account_status=account_status,
        specimen_preview=specimen_preview,
        db_path=db_path,
    )
    emb_arr = np.asarray(embedding, dtype=np.float32).ravel()
    emb_enc = encrypt_embedding(emb_arr)
    emb_hash = sha256_bytes(emb_arr.tobytes())
    ref_id = str(uuid.uuid4())
    created_at = _utc_now()

    with _connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO SignatureRef (ref_id, account_id, embedding_enc, embedding_sha256, enrolled_by, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (ref_id, account_id, sqlite3.Binary(emb_enc), emb_hash, enrolled_by, created_at),
        )
        conn.commit()

    return {
        "ref_id": ref_id,
        "account_id": account_id,
        "holder_name": holder_name,
        "bank_code": bank_code,
        "branch_name": branch_name,
        "ifsc_code": ifsc_code,
        "account_type": account_type,
        "account_status": account_status,
        "specimen_preview": specimen_preview,
        "embedding_sha256": emb_hash,
        "enrolled_by": enrolled_by,
        "created_at": created_at,
    }


def get_latest_signature_embedding(
    account_id: str,
    db_path: Path = DEFAULT_DB_PATH,
) -> Optional[Dict[str, Any]]:
    """Fetches and decrypts the latest enrolled signature embedding for an account."""
    init_database(db_path)
    with _connect(db_path) as conn:
        row = conn.execute(
            """
            SELECT s.ref_id, s.account_id, s.embedding_enc, s.embedding_sha256, s.created_at, a.holder_name
            FROM SignatureRef s
            JOIN Account a ON a.account_id = s.account_id
            WHERE s.account_id = ?
            ORDER BY s.created_at DESC
            LIMIT 1
            """,
            (account_id,),
        ).fetchone()
    if not row:
        return None
    emb = decrypt_embedding(row["embedding_enc"])
    return {
        "ref_id": row["ref_id"],
        "account_id": row["account_id"],
        "holder_name": row["holder_name"],
        "embedding": emb,
        "embedding_sha256": row["embedding_sha256"],
        "created_at": row["created_at"],
    }


def list_enrolled_accounts(db_path: Path = DEFAULT_DB_PATH) -> List[Dict[str, Any]]:
    """Lists CBS accounts with metadata, signature reference count, and specimen preview."""
    init_database(db_path)
    with _connect(db_path) as conn:
        rows = conn.execute(
            """
            SELECT a.account_id, a.holder_name, a.bank_code, a.branch_name,
                   a.ifsc_code, a.account_type, a.account_status, a.specimen_preview,
                   a.created_at,
                   COUNT(s.ref_id) AS ref_count,
                   MAX(s.created_at) AS last_enrolled_at
            FROM Account a
            LEFT JOIN SignatureRef s ON s.account_id = a.account_id
            GROUP BY a.account_id
            ORDER BY a.account_id ASC
            """
        ).fetchall()
    return [dict(r) for r in rows]


def get_account_details(account_id: str, db_path: Path = DEFAULT_DB_PATH) -> Optional[Dict[str, Any]]:
    """Looks up a single CBS account by account_id (case-insensitive) with biometric status."""
    init_database(db_path)
    norm_id = account_id.strip()
    if not norm_id:
        return None
    with _connect(db_path) as conn:
        row = conn.execute(
            """
            SELECT a.account_id, a.holder_name, a.bank_code, a.branch_name,
                   a.ifsc_code, a.account_type, a.account_status, a.specimen_preview,
                   a.created_at,
                   COUNT(s.ref_id) AS ref_count,
                   MAX(s.created_at) AS last_enrolled_at,
                   (SELECT sr.embedding_sha256 FROM SignatureRef sr
                    WHERE sr.account_id = a.account_id
                    ORDER BY sr.created_at DESC LIMIT 1) AS embedding_sha256
            FROM Account a
            LEFT JOIN SignatureRef s ON s.account_id = a.account_id
            WHERE UPPER(a.account_id) = UPPER(?)
            GROUP BY a.account_id
            """,
            (norm_id,),
        ).fetchone()
    if not row:
        return None
    rec = dict(row)
    rec["has_signature"] = int(rec.get("ref_count") or 0) > 0
    return rec


def save_check_audit(
    check_id: Optional[str],
    account_id: Optional[str],
    layout_used: str,
    image_hash: str,
    expected_payee: Optional[str],
    expected_amount: Optional[float],
    submitted_by: str,
    extracted_fields: Dict[str, Any],
    risk_summary: Dict[str, Any],
    branch_scores: Dict[str, float],
    heatmap_path: Optional[str],
    report_path: Optional[str],
    db_path: Path = DEFAULT_DB_PATH,
) -> Dict[str, Any]:
    """Persists Check, ExtractedField rows, and AuditResult atomically."""
    init_database(db_path)
    cid = check_id or str(uuid.uuid4())
    aid = str(uuid.uuid4())
    now = _utc_now()

    with _connect(db_path) as conn:
        if account_id:
            acc = conn.execute(
                "SELECT account_id FROM Account WHERE account_id = ?", (account_id,)
            ).fetchone()
            if not acc:
                conn.execute(
                    "INSERT INTO Account (account_id, holder_name, bank_code, created_at) VALUES (?, ?, ?, ?)",
                    (account_id, expected_payee or "Unenrolled Account", "CTS_INDIA", now),
                )

        conn.execute(
            """
            INSERT INTO "Check" (
                check_id, account_id, layout_used, image_hash,
                expected_payee, expected_amount, submitted_by, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (cid, account_id, layout_used, image_hash, expected_payee, expected_amount, submitted_by, now),
        )

        fields_dict = extracted_fields.get("fields", {})
        for fname, fdata in fields_dict.items():
            fid = str(uuid.uuid4())
            bbox = fdata.get("bounding_box")
            bbox_json = json.dumps(list(bbox)) if bbox is not None else None
            conn.execute(
                """
                INSERT INTO ExtractedField (
                    field_id, check_id, field_name, raw_text, normalized_val, confidence, bbox_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fid,
                    cid,
                    fname,
                    fdata.get("raw_text", fdata.get("text", "")),
                    fdata.get("normalized_val", fdata.get("text", "")),
                    float(fdata.get("confidence", 0.0)) if fdata.get("confidence") is not None else None,
                    bbox_json,
                ),
            )

        conn.execute(
            """
            INSERT INTO AuditResult (
                audit_id, check_id, risk_score, risk_level,
                amount_score, payee_score, sig_score, tamper_score,
                reasons_json, missing_checks_json, heatmap_path, report_path,
                reviewer_decision, reviewed_by, reviewed_at, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, NULL, NULL, ?)
            """,
            (
                aid,
                cid,
                int(risk_summary["risk_score"]),
                str(risk_summary["risk_level"]),
                float(branch_scores.get("amount_score", 0.0)),
                float(branch_scores.get("payee_score", 0.0)),
                float(branch_scores.get("sig_score", 0.0)),
                float(branch_scores.get("tamper_score", 0.0)),
                json.dumps(risk_summary.get("reasons", [])),
                json.dumps(risk_summary.get("missing_checks", [])),
                heatmap_path,
                report_path,
                now,
            ),
        )
        conn.commit()

    return {"check_id": cid, "audit_id": aid, "created_at": now}


def get_check_record(check_id: str, db_path: Path = DEFAULT_DB_PATH) -> Optional[Dict[str, Any]]:
    """Retrieves full stored Check, ExtractedFields, and AuditResult by check_id."""
    init_database(db_path)
    with _connect(db_path) as conn:
        chk = conn.execute('SELECT * FROM "Check" WHERE check_id = ?', (check_id,)).fetchone()
        if not chk:
            return None
        audit = conn.execute("SELECT * FROM AuditResult WHERE check_id = ?", (check_id,)).fetchone()
        fields = conn.execute(
            "SELECT field_id, field_name, raw_text, normalized_val, confidence, bbox_json FROM ExtractedField WHERE check_id = ?",
            (check_id,),
        ).fetchall()

    out: Dict[str, Any] = dict(chk)
    if audit:
        a_dict = dict(audit)
        a_dict["reasons"] = json.loads(a_dict.pop("reasons_json", "[]"))
        a_dict["missing_checks"] = json.loads(a_dict.pop("missing_checks_json", "[]"))
        out["audit"] = a_dict
    else:
        out["audit"] = None

    out["extracted_fields"] = [
        {
            **dict(f),
            "bbox": json.loads(f["bbox_json"]) if f["bbox_json"] else None,
        }
        for f in fields
    ]
    return out


def update_reviewer_decision(
    check_id: str,
    decision: str,
    reviewed_by: str,
    reviewer_notes: Optional[str] = None,
    db_path: Path = DEFAULT_DB_PATH,
) -> Dict[str, Any]:
    """Records one-time auditor/admin decision ('approve', 'reject', 'hold') and optional notes on AuditResult."""
    norm_dec = decision.strip().lower()
    if norm_dec not in ("approve", "reject", "hold"):
        raise ValueError(f"Invalid decision '{decision}'. Must be approve, reject, or hold.")

    init_database(db_path)
    now = _utc_now()
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT audit_id, reviewer_decision FROM AuditResult WHERE check_id = ?",
            (check_id,),
        ).fetchone()
        if not row:
            raise KeyError(f"Check '{check_id}' not found.")
        current_dec = row["reviewer_decision"]
        if current_dec is not None and current_dec != "hold":
            raise PermissionError(f"Check '{check_id}' already finalized as '{current_dec}'.")
        if current_dec == "hold" and norm_dec == "hold":
            raise PermissionError(f"Check '{check_id}' is already on hold; transition to approve or reject.")

        conn.execute(
            """
            UPDATE AuditResult
            SET reviewer_decision = ?, reviewer_notes = ?, reviewed_by = ?, reviewed_at = ?
            WHERE check_id = ?
            """,
            (norm_dec, reviewer_notes, reviewed_by, now, check_id),
        )
        conn.commit()

    return {
        "check_id": check_id,
        "reviewer_decision": norm_dec,
        "reviewer_notes": reviewer_notes,
        "reviewed_by": reviewed_by,
        "reviewed_at": now,
    }


def fetch_paginated_log(
    page: int = 1,
    page_size: int = 20,
    risk_level: Optional[str] = None,
    decision: Optional[str] = None,
    query: Optional[str] = None,
    db_path: Path = DEFAULT_DB_PATH,
) -> Dict[str, Any]:
    """Returns paginated audit trail joining Check, AuditResult, and payee/amount fields."""
    init_database(db_path)
    page = max(1, page)
    page_size = min(100, max(1, page_size))
    offset = (page - 1) * page_size

    where_clauses = ["1=1"]
    params: List[Any] = []

    if risk_level and risk_level.upper() != "ALL":
        where_clauses.append("UPPER(a.risk_level) LIKE ?")
        params.append(f"%{risk_level.upper()}%")
    if decision and decision.upper() != "ALL":
        if decision.lower() == "pending":
            where_clauses.append("a.reviewer_decision IS NULL")
        else:
            where_clauses.append("LOWER(a.reviewer_decision) = ?")
            params.append(decision.lower())
    if query:
        where_clauses.append("(c.check_id LIKE ? OR c.account_id LIKE ? OR c.expected_payee LIKE ? OR ef_payee.normalized_val LIKE ?)")
        q_like = f"%{query}%"
        params.extend([q_like, q_like, q_like, q_like])

    where_sql = " AND ".join(where_clauses)

    base_from = f"""
        FROM "Check" c
        JOIN AuditResult a ON a.check_id = c.check_id
        LEFT JOIN ExtractedField ef_payee ON ef_payee.check_id = c.check_id AND ef_payee.field_name = 'payee'
        LEFT JOIN ExtractedField ef_amt ON ef_amt.check_id = c.check_id AND ef_amt.field_name = 'amount_numbers'
        WHERE {where_sql}
    """

    with _connect(db_path) as conn:
        total = conn.execute(f"SELECT COUNT(*) {base_from}", params).fetchone()[0]
        rows = conn.execute(
            f"""
            SELECT c.check_id, c.account_id, c.layout_used, c.image_hash, c.expected_payee, c.expected_amount,
                   c.submitted_by, c.created_at,
                   a.audit_id, a.risk_score, a.risk_level, a.amount_score, a.payee_score, a.sig_score, a.tamper_score,
                   a.reasons_json, a.missing_checks_json, a.heatmap_path, a.report_path,
                   a.reviewer_decision, a.reviewer_notes, a.reviewed_by, a.reviewed_at,
                   ef_payee.normalized_val AS payee_extracted,
                   ef_amt.normalized_val AS amount_extracted
            {base_from}
            ORDER BY c.created_at DESC
            LIMIT ? OFFSET ?
            """,
            params + [page_size, offset],
        ).fetchall()

    items = []
    for r in rows:
        d = dict(r)
        d["reasons"] = json.loads(d.pop("reasons_json", "[]"))
        d["missing_checks"] = json.loads(d.pop("missing_checks_json", "[]"))
        items.append(d)

    return {
        "page": page,
        "page_size": page_size,
        "total": total,
        "total_pages": max(1, (total + page_size - 1) // page_size),
        "items": items,
    }
