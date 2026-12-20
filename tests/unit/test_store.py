from jira_metric_detective.demo import synthetic_dataset
from jira_metric_detective.storage import DuckDBStore


def test_upsert_is_idempotent() -> None:
    issues, events = synthetic_dataset()
    store = DuckDBStore()
    try:
        store.upsert(issues, events)
        store.upsert(issues, events)
        assert len(store.issues("DEMO")) == len(issues)
        assert len(store.events("DEMO")) == len(events)
    finally:
        store.close()
