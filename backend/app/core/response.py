from typing import Any


def success(data: Any = None, message: str = "操作成功", code: int = 200) -> dict[str, Any]:
    return {"code": code, "message": message, "data": data}
