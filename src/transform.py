import logging
import numpy as np
import pandas as pd
from config import (
    ALLOWED_CATEGORIES,
    CATEGORY_CORRECTIONS,
    DATE_FORMATS,
    MIN_QUANTITY,
)
from exceptions import DataValidationError
from validation import validate_data
from timing import log_time

def clean_text_columns(df: pd.DataFrame, columns: list) -> pd.DataFrame:
    df = df.copy()
    for col in columns:
        mask = df[col].notna()
        df.loc[mask, col] = (
            df.loc[mask, col]
            .astype(str)
            .str.strip()
            .str.replace(r'\s+', ' ', regex=True)
            .str.title()
        )
    return df


def fix_category(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df['category'] = df['category'].replace(CATEGORY_CORRECTIONS)

    # Only real values can be invalid. Missing values are skipped.
    invalid_mask = df['category'].notna() & ~df['category'].isin(
        ALLOWED_CATEGORIES
    )
    if invalid_mask.any():
        logging.warning(
            f'Unknown categories replaced with NaN: {df.loc[invalid_mask, "category"].unique()}'
        )
        df.loc[invalid_mask, 'category'] = np.nan

    return df


def fix_category_by_product(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # The product is the reliable column. Its most common category is the right one.
    main_category = (
        df.dropna(subset=['category'])
        .groupby('product')['category']
        .agg(lambda s: s.mode().iloc[0])
    )
    expected = df['product'].map(main_category)

    wrong = expected.notna() & (
        df['category'].isna() | (df['category'] != expected)
    )
    if wrong.any():
        logging.warning(
            f'Fixed {wrong.sum()} rows where the category did not match the product.'
        )
        df.loc[wrong, 'category'] = expected[wrong]
    return df


def parse_dates(series: pd.Series) -> pd.Series:
    series = series.astype(str).str.strip()
    parsed = pd.Series(pd.NaT, index=series.index, dtype='datetime64[ns]')

    # Try each known format and fill only the dates still missing.
    for date_format in DATE_FORMATS:
        attempt = pd.to_datetime(series, format=date_format, errors='coerce')
        parsed = parsed.fillna(attempt)

    # A date with no matching format is an error, never a guess.
    unparsed = series[parsed.isna()]
    if not unparsed.empty:
        raise DataValidationError(
            f'Unknown date formats: {list(unparsed.unique()[:5])}'
        )
    return parsed


def clean_dates(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df['order_date'] = parse_dates(df['order_date'])
    return df


def clean_prices(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    cleaned = (
        df['unit_price']
        .astype(str)
        .str.replace('EGP', '', case=False, regex=False)
        .str.replace(',', '', regex=False)
        .str.strip()
    )
    prices_float = pd.to_numeric(cleaned, errors='raise')
    if not (prices_float % 1 == 0).all():
        raise DataValidationError('Non-zero decimal values found in unit_price!')
    df['unit_price'] = prices_float.astype('int64')
    return df


def clean_emails(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    mask = df['email'].notna()
    df.loc[mask, 'email'] = (
        df.loc[mask, 'email'].astype(str).str.strip().str.lower()
    )
    invalid_email_mask = mask & (~df['email'].str.contains('@', na=False))
    df.loc[invalid_email_mask, 'email'] = np.nan
    return df


def clean_quantity(df: pd.DataFrame) -> pd.DataFrame:
    # Rules: text is an error, below the minimum is removed, missing is kept.
    df = df.copy()
    df['quantity'] = pd.to_numeric(df['quantity'])

    # A missing quantity gives False here, so those rows stay.
    too_small = df['quantity'] < MIN_QUANTITY
    logging.info(
        f'Removed {too_small.sum()} rows with quantity below {MIN_QUANTITY}.'
    )
    df = df[~too_small].copy()

    logging.info(f'Rows with missing quantity kept: {df["quantity"].isna().sum()}')
    df['quantity'] = df['quantity'].astype('Int64')
    return df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    before_count = len(df)
    df = df.drop_duplicates()
    removed_count = before_count - len(df)
    logging.info(f'Removed {removed_count} duplicate rows.')
    return df


@log_time
def transform(df: pd.DataFrame) -> pd.DataFrame:
    logging.info('Starting transformation layer...')
    text_cols = ['customer_name', 'city', 'category', 'product', 'status']

    df_clean = (
        df.pipe(clean_text_columns, columns=text_cols)
        .pipe(fix_category)
        .pipe(fix_category_by_product)
        .pipe(clean_dates)
        .pipe(clean_prices)
        .pipe(clean_emails)
        .pipe(clean_quantity)
        .pipe(remove_duplicates)
        .pipe(validate_data)
    )

    return df_clean