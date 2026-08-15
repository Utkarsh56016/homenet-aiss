"""Core domain exceptions and errors for HomeNet-AiSS."""


class HomeNetAiSSError(Exception):
    """Base exception class for all HomeNet-AiSS errors."""
    pass


class FinalTestAccessBlockedError(HomeNetAiSSError):
    """Raised when an execution path attempts to access final-test partitions in development mode."""
    pass


class EvidenceOverwriteBlockedError(HomeNetAiSSError):
    """Raised when an attempt is made to overwrite an existing experiment run or attempt artifact."""
    pass


class PreprocessingIntegrityError(HomeNetAiSSError):
    """Raised when preprocessing encounters unrecoverable data integrity violations (e.g. all-NaN features)."""
    pass


class SchemaMismatchError(HomeNetAiSSError):
    """Raised when feature schema order, count, or header hash deviates from the frozen contract."""
    pass


class ManifestIntegrityError(HomeNetAiSSError):
    """Raised when dataset CSV files deviate from authoritative SHA-256 acquisition manifests."""
    pass


class SplitIntegrityError(HomeNetAiSSError):
    """Raised when partition boundaries or sample counts deviate from frozen split contracts."""
    pass


class LeakageProtectionError(HomeNetAiSSError):
    """Raised when data leakage between training, validation, and test boundaries is detected."""
    pass


class ContractParityError(HomeNetAiSSError):
    """Raised when runtime configuration deviates from governed Phase 0 scientific contracts."""
    pass
