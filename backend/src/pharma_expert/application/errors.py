"""Application-level failures raised by infrastructure adapters."""


class StorageUnavailableError(RuntimeError):
    """The configured storage adapter cannot complete an operation."""
