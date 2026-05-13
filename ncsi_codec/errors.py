class NcsiCodecError(Exception):
    """Base class for NC-SI codec failures."""


class DecodeError(NcsiCodecError):
    """Raised when bytes cannot be decoded as an NC-SI Payload."""


class EncodeError(NcsiCodecError):
    """Raised when a model cannot be encoded as an NC-SI Payload."""


class ValidationError(DecodeError):
    """Raised when an NC-SI Payload is structurally complete but invalid."""
