"""Include the synthetic concurrent PDF check in root unittest discovery."""
from qa.test_snapshot_concurrency import SnapshotConcurrency

__all__ = ["SnapshotConcurrency"]
