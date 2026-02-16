# State Versioning & Migration Engine
class StateMigration:
    from_version: int
    to_version: int

    def migrate(self, raw: dict) -> dict:
        raise NotImplementedError


# Migration (v1 → v2)
class MigrationV1ToV2(StateMigration):
    from_version = 1
    to_version = 2

    def migrate(self, raw: dict) -> dict:
        raw.setdefault("language", "en")
        raw.setdefault("tone", "neutral")
        raw["version"] = 2
        return raw


# Migration Registry
MIGRATIONS = {
    (1, 2): MigrationV1ToV2(),
}


def migrate_state(raw: dict) -> dict:
    version = raw.get("version", 1)

    while version < CURRENT_STATE_VERSION:
        key = (version, version + 1)
        if key not in MIGRATIONS:
            raise RuntimeError(f"No migration path from v{version}")
        raw = MIGRATIONS[key].migrate(raw)
        version = raw["version"]

    return raw

