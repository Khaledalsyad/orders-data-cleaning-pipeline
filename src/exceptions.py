class PipelineError(Exception):
    pass

class DataValidationError(PipelineError):
    pass

class PipelineSecurityError(PipelineError):
    pass
