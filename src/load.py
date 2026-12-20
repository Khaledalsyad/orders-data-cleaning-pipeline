import logging
from pathlib import Path
import pandas as pd
from exceptions import DataValidationError, PipelineSecurityError
from timing import log_time

@log_time
def load(df: pd.DataFrame, output_path: Path, source_path: Path) -> None:
    if output_path.resolve() == source_path.resolve():
        raise PipelineSecurityError(
            'Security error: Output path matches source path!'
        )

    logging.info(f'Saving cleaned data to: {output_path}')
    # Dates stay real dates until this point. Format them only when writing.
    df.to_csv(output_path, index=False, date_format='%Y-%m-%d')

    df_reloaded = pd.read_csv(output_path)
    if df_reloaded.shape != df.shape:
        raise DataValidationError('Shape mismatch after saving!')

    if list(df_reloaded.columns) != list(df.columns):
        raise DataValidationError('Column mismatch after saving!')

    logging.info('Data loaded and verified successfully.')