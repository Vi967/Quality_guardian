# services/cleaner.py
import pandas as pd
import numpy as np


class SimpleDataCleaner:
    """
    Clean only missing/blank values, without changing column dtypes.

    Rules:
    - Use df.dtypes as-is (from read_csv / upload).
    - Convert empty / whitespace-only strings to NaN.
    - For numeric dtypes: NaN -> 0  (keeps numeric dtype).
    - For non-numeric dtypes: NaN -> 'null' (keeps object/string dtype).
    - No pd.to_numeric, no guessing types, no normalization of values.
    """

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def clean(self) -> pd.DataFrame:
        if self.df.empty:
            return self.df

        df_cleaned = self.df.copy()
        df_cleaned.columns = df_cleaned.columns.astype(str)

        print("SimpleDataCleaner – dtypes IN:")
        print(df_cleaned.dtypes)

        # Treat empty strings or whitespace as missing. [web:44][web:46]
        df_cleaned = df_cleaned.replace(r"^\s*$", pd.NA, regex=True)

        for col in df_cleaned.columns:
            series = df_cleaned[col]

            if pd.api.types.is_numeric_dtype(series):
                # Numeric columns: fill NaN with 0 (dtype stays numeric). [web:45]
                series = series.fillna(0)
            else:
                # Non-numeric: fill NaN with 'null' (dtype stays object/string).
                series = series.fillna("null")

            df_cleaned[col] = series

        print("SimpleDataCleaner – dtypes OUT:")
        print(df_cleaned.dtypes)

        return df_cleaned


def normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """
    Z-score normalize numeric columns AFTER cleaning.
    Only numeric dtypes are affected. [web:50]
    """
    if df.empty:
        return df

    df_norm = df.copy()

    for col in df_norm.columns:
        series = df_norm[col]
        if pd.api.types.is_numeric_dtype(series):
            if series.std() > 0:
                series = (series - series.mean()) / series.std()
            series = series.fillna(0)
            df_norm[col] = series

    return df_norm
