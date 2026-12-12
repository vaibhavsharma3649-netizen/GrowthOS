from app.models import AuditLog


def write_audit(
    db,
    org_id: str,
    user_id: str | None,
    action: str,
    entity_type: str,
    entity_id: str,
    meta: dict | None = None,
) -> AuditLog:
    row = AuditLog(
        org_id=org_id,
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        meta_json=meta or {},
    )
    db.add(row)
    db.flush()
    return row
