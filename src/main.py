import logging
from pathlib import Path
import sys
from exceptions import PipelineError
from extract import extract_data
from load import load
from transform import transform

BASE_DIR = Path(__file__).resolve().parent.parent
LOG_FILE = BASE_DIR / 'logs' / 'pipeline.log'

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

def main():
    input_file = BASE_DIR / 'data' / 'orders_raw.csv'
    output_file = BASE_DIR / 'data' / 'orders_cleaned.csv'

    try:
        raw_df = extract_data(input_file)
        rows_before = len(raw_df)

        clean_df = transform(raw_df)
        rows_after = len(clean_df)

        load(clean_df, output_file, input_file)

        print('\n' + '=' * 40)
        print('ETL Pipeline Execution Report:')
        print(f'Rows before cleaning : {rows_before}')
        print(f'Rows after cleaning  : {rows_after}')
        print(f'Total rows removed   : {rows_before - rows_after}')
        print('=' * 40)

    except PipelineError as e:
        logging.exception(f'Pipeline failed due to a data or security rule violation: {e}')
        sys.exit(1)
    except Exception as e:
        logging.exception(f'Pipeline failed due to an unexpected error: {e}')
        sys.exit(1)

if __name__ == '__main__':
    main()
