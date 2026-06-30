"""DummyDataset — minimal adapter implementation proving SDK independence."""
from pathlib import Path
from traceos.adapter_sdk.base import DatasetAdapter

class DummyDataset(DatasetAdapter):
    @property
    def adapter_id(self) -> str:
        return "dummy"
    def download(self, spec) -> Path:
        cache = Path(getattr(spec, "cache_dir", "./cache")).expanduser().resolve()
        cache.mkdir(parents=True, exist_ok=True)
        (cache / "dummy_data.txt").write_text("dummy")
        return cache
    def info(self, spec) -> dict:
        return {"name": "dummy", "plugin": "dummy", "format": "fake"}
    def validate(self, spec) -> list[str]:
        return []
