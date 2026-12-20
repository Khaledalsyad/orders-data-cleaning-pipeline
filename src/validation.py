import logging
import pandas as pd
from config import (
    ALLOWED_CATEGORIES,
    ALLOWED_CITIES,
    ALLOWED_STATUSES,
    DATE_MAX,
    DATE_MIN,
    MIN_QUANTITY,
    REQUIRED_COLUMNS,
)
from exceptions import DataValidationError
from timing import log_time


def check_allowed_values(df: pd.DataFrame, column: str, allowed: set) -> None:
    # Missing values are ignored here; check_no_nulls handles them.
    invalid = set(df[column].dropna().unique()) - allowed
    if invalid:
        raise DataValidationError(
            f"Invalid values in '{column}': {sorted(invalid)}"
        )


def check_no_nulls(df: pd.DataFrame, columns: list) -> None:
    null_counts = df[columns].isna().sum()
    null_counts = null_counts[null_counts > 0]
    if not null_counts.empty:
        raise DataValidationError(
            f'Nulls in required columns: {null_counts.to_dict()}'
        )


@log_time
def validate_data(df: pd.DataFrame) -> pd.DataFrame:
    logging.info('Starting final data quality validation...')

    if not df['order_id'].is_unique:
        raise DataValidationError('Validation failed: Duplicate order_id found!')


    check_no_nulls(df, REQUIRED_COLUMNS)
    check_allowed_values(df, 'city', ALLOWED_CITIES)
    check_allowed_values(df, 'status', ALLOWED_STATUSES)
    check_allowed_values(df, 'category', ALLOWED_CATEGORIES)


    # Missing quantity is allowed, but a real value must not be too small.
    if (df['quantity'].dropna() < MIN_QUANTITY).any():
        raise DataValidationError(
            f'Validation failed: Quantity below {MIN_QUANTITY} found!'
        )
    missing_quantity = df['quantity'].isna().sum()
    logging.info(f'Rows with missing quantity (kept by decision): {missing_quantity}')


    # Dates must be real dates inside the expected range.
    if not pd.api.types.is_datetime64_any_dtype(df['order_date']):
        raise DataValidationError('order_date is not a datetime column!')
    first_date = df['order_date'].min()
    last_date = df['order_date'].max()
    if first_date < pd.Timestamp(DATE_MIN) or last_date > pd.Timestamp(DATE_MAX):
        raise DataValidationError(
            f'order_date outside {DATE_MIN} to {DATE_MAX}: '
            f'{first_date.date()} to {last_date.date()}'
        )


    if not pd.api.types.is_integer_dtype(df['unit_price']):
        raise DataValidationError('unit_price dtype is not integer!')

    if str(df['quantity'].dtype) != 'Int64':
        raise DataValidationError('quantity dtype is not Int64!')


    # Each product must belong to exactly one category.
    category_counts = df.groupby('product')['category'].nunique()
    inconsistent_products = category_counts[category_counts > 1]
    if not inconsistent_products.empty:
        raise DataValidationError(
            f'Products mapped to multiple categories: {inconsistent_products.to_dict()}'
        )

    logging.info('All data quality checks passed successfully!')
    return df