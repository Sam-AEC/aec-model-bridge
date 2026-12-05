class RevitMCPError(Exception):
    """Base exception for MCP helpers."""


class WorkspaceViolation(RevitMCPError):
    """Raised when a tool targets a path outside the sandbox."""


class SchemaValidationError(RevitMCPError):
    """Presented when inputs fail the declared JSON schema."""


class BridgeContractError(SchemaValidationError, ValueError):
    """A payload for an add-in command does not match contracts/bridge-commands.json; nothing was sent."""


class InvalidArgument(RevitMCPError, ValueError):
    """The caller passed a malformed argument (for example a plan_id that is not an id); nothing ran."""


class BridgeError(RevitMCPError):
    """Signals communication or response issues with the bridge."""


class CommandFailed(BridgeError):
    """Revit ran the command and it failed (as opposed to a lost connection or an expired id).

    Only this error settles an in-flight approved action as failed; the others leave the outcome unknown."""

    def __init__(self, message: str, payload: dict | None = None) -> None:
        super().__init__(message)
        self.payload = payload
