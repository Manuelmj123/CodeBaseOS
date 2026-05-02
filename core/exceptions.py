class CodebaseOSError(Exception):
    """Base exception for CodebaseOS."""


class ConfigurationError(CodebaseOSError):
    """Raised when CodebaseOS configuration is invalid or missing."""


class ScanError(CodebaseOSError):
    """Raised when a repository scan fails."""


class AdapterError(CodebaseOSError):
    """Raised when a project adapter fails."""


class AgentError(CodebaseOSError):
    """Raised when an agent cannot complete its task."""


class SkillError(CodebaseOSError):
    """Raised when a skill cannot complete its task."""


class MCPServerError(CodebaseOSError):
    """Raised when an MCP server operation fails."""