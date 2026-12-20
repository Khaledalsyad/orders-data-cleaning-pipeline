import logging
from pathlib import Path
import pandas as pd
from config import EXPECTED_COLUMNS
from exceptions import DataValidationError
from timing import log_time

@log_time
def extract_data(file_path: Path) -> pd.DataFrame:
    logging.info(f'Starting data extraction from: {file_path}')
    if not file_path.exists():
        raise FileNotFoundError(f'Source file not found at: {file_path}')

    df = pd.read_csv(file_path)
    logging.info(f'Extraction successful. Shape: {df.shape}')

    # Check the columns, not the row count, so new files still work.
    missing_columns = set(EXPECTED_COLUMNS) - set(df.columns)
    if missing_columns:
        raise DataValidationError(
            f'Missing columns in source file: {sorted(missing_columns)}'
        )
    if df.empty:
        raise DataValidationError('Source file has no rows!')
    return df