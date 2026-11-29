class ServiceUnavailableError(RuntimeError):
    """A required external capability is not configured or reachable."""


class EvidenceError(RuntimeError):
    """Evidence failed a relevance, source, or citation integrity check."""
