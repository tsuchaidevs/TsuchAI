import time
import pytest
from tsuchai.utils.cache import SimpleCache


class TestSimpleCache:
    def test_set_and_get(self):
        c = SimpleCache(ttl=60)
        c.set("key", "value")
        assert c.get("key") == "value"

    def test_missing_key_returns_none(self):
        c = SimpleCache(ttl=60)
        assert c.get("nonexistent") is None

    def test_expired_entry_returns_none(self):
        c = SimpleCache(ttl=1)
        c.set("key", "value")
        time.sleep(1.1)
        assert c.get("key") is None

    def test_clear_empties_cache(self):
        c = SimpleCache(ttl=60)
        c.set("a", 1)
        c.set("b", 2)
        c.clear()
        assert len(c) == 0

    def test_max_size_evicts_oldest(self):
        c = SimpleCache(ttl=60, max_size=2)
        c.set("a", 1)
        time.sleep(0.01)
        c.set("b", 2)
        c.set("c", 3)  # should evict "a"
        assert len(c) == 2
        assert c.get("a") is None

    def test_len_correct(self):
        c = SimpleCache(ttl=60)
        assert len(c) == 0
        c.set("x", 1)
        assert len(c) == 1

    def test_overwrite_updates_value(self):
        c = SimpleCache(ttl=60)
        c.set("key", "old")
        c.set("key", "new")
        assert c.get("key") == "new"
