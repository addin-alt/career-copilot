from career_copilot.models import ApplicationRecord
from career_copilot.storage import ApplicationStore, StorageError


def test_application_store_create_list_update_delete(tmp_path):
    store = ApplicationStore(tmp_path / "applications.db")
    created = store.create(ApplicationRecord(company="Acme", role="Backend Engineer", status="saved"))

    assert created.id is not None
    assert created.company == "Acme"

    records = store.list()
    assert len(records) == 1
    assert records[0].role == "Backend Engineer"

    updated = store.update_status(created.id, "interview")
    assert updated is not None
    assert updated.status == "interview"

    assert store.delete(created.id) is True
    assert store.list() == []


def test_application_store_rejects_invalid_status(tmp_path):
    store = ApplicationStore(tmp_path / "applications.db")
    try:
        store.create(ApplicationRecord(company="Acme", role="Backend Engineer", status="unknown"))  # type: ignore[arg-type]
    except StorageError as exc:
        assert "Invalid status" in str(exc)
    else:
        raise AssertionError("Expected StorageError for invalid status")
