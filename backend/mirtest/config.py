import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv


class AppConfig:

    def __init__(self, base_dir: Path) -> None:
        self.base_dir = base_dir
        load_dotenv(base_dir / ".env", override=False)

        yaml_path = os.getenv("CONFIG_YAML_PATH", str(base_dir / "config" / "local.yaml"))
        self.yaml_values = self._load_yaml(Path(yaml_path))

    def get(self, name: str, default: Any = None) -> Any:
        if name in os.environ:
            return os.environ[name]
        if name in self.yaml_values:
            return self.yaml_values[name]
        return default

    def get_bool(self, name: str, default: bool = False) -> bool:
        value = self.get(name, default)
        if isinstance(value, bool):
            return value
        return str(value).strip().lower() in {"1", "true", "yes", "on"}

    def get_int(self, name: str, default: int) -> int:
        return int(self.get(name, default))

    def get_csv(self, name: str, default: str = "") -> list[str]:
        value = self.get(name, default)
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return [item.strip() for item in str(value).split(",") if item.strip()]

    def _load_yaml(self, path: Path) -> dict[str, Any]:
        if not path.exists():
            return {}

        import yaml
        with path.open("r", encoding="utf-8") as file:
            loaded = yaml.safe_load(file) or {}

        if not isinstance(loaded, dict):
            return {}
        return {str(key): value for key, value in loaded.items()}
