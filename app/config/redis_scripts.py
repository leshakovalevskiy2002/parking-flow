from pathlib import Path

_SCRIPTS_DIR = Path(__file__).parent / "redis_scripts"


def _load_script(name: str) -> str:
    return (_SCRIPTS_DIR / f"{name}.lua").read_text(encoding="utf-8")


ROTATE_REFRESH_LUA = _load_script("rotate_refresh")
LOGOUT_LUA = _load_script("logout")
