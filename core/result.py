from dataclasses import dataclass, field
from typing import Any


@dataclass
class CodebaseOSResult:
    success: bool
    message: str
    data: Any = None
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)

    @staticmethod
    def ok(message: str, data: Any = None, warnings: list[str] | None = None) -> "CodebaseOSResult":
        return CodebaseOSResult(
            success=True,
            message=message,
            data=data,
            warnings=warnings or [],
            errors=[],
        )

    @staticmethod
    def fail(message: str, errors: list[str] | None = None, data: Any = None) -> "CodebaseOSResult":
        return CodebaseOSResult(
            success=False,
            message=message,
            data=data,
            warnings=[],
            errors=errors or [],
        )