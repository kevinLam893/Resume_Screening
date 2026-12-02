import email
import imaplib
from email.header import decode_header
from typing import Optional

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.response import BusinessException
from app.services.ingest import ingest_text_attachment


def _decode_mime(value: Optional[str]) -> str:
    if not value:
        return ""
    parts = decode_header(value)
    out = []
    for data, charset in parts:
        if isinstance(data, bytes):
            out.append(data.decode(charset or "utf-8", errors="ignore"))
        else:
            out.append(data)
    return "".join(out)


async def sync_mailbox(db: Session, user_id: Optional[int] = None) -> dict:
    settings = get_settings()
    if not settings.imap_enabled or not settings.imap_host or not settings.imap_username:
        raise BusinessException("邮箱 IMAP 未配置或未启用", code=40010)

    imported = 0
    skipped = 0
    errors: list[str] = []

    mail = imaplib.IMAP4_SSL(settings.imap_host, settings.imap_port)
    try:
        mail.login(settings.imap_username, settings.imap_password)
        mail.select(settings.imap_folder)
        status, data = mail.search(None, "UNSEEN")
        if status != "OK":
            raise BusinessException("IMAP 搜索失败", code=50010, http_status=500)
        ids = data[0].split()
        for num in ids:
            status, msg_data = mail.fetch(num, "(RFC822)")
            if status != "OK":
                continue
            msg = email.message_from_bytes(msg_data[0][1])
            message_id = msg.get("Message-ID") or f"imap-{num.decode()}"
            for part in msg.walk():
                if part.get_content_disposition() != "attachment":
                    continue
                filename = _decode_mime(part.get_filename()) or "attachment.bin"
                if not filename.lower().endswith((".pdf", ".docx", ".doc", ".txt")):
                    skipped += 1
                    continue
                payload = part.get_payload(decode=True) or b""
                try:
                    await ingest_text_attachment(
                        db,
                        filename=filename,
                        content=payload,
                        message_id=message_id,
                        user_id=user_id,
                    )
                    imported += 1
                except BusinessException as exc:
                    if exc.code == 40901:
                        skipped += 1
                    else:
                        errors.append(str(exc))
                except Exception as exc:
                    errors.append(f"{filename}:{exc}")
            mail.store(num, "+FLAGS", "\\Seen")
    finally:
        try:
            mail.logout()
        except Exception:
            pass

    return {"imported": imported, "skipped": skipped, "errors": errors}
