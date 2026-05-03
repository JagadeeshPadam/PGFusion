class PGFusionError(Exception):
    """Base exception for PGFusion"""
    pass

class DatabaseConnectionError(PGFusionError):
    """Raised when the database connection fails"""
    pass

class InvalidJSONBError(PGFusionError):
    """Raised when invalid JSON data is provided"""
    pass

class VectorDimensionMismatch(PGFusionError):
    """Raised when the provided vector does not match the configured dimensions"""
    pass

class DocumentNotFoundError(PGFusionError):
    """Raised when a document is not found"""
    pass
