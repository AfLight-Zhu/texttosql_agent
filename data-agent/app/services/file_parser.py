import io
import re
from dataclasses import dataclass

import pandas as pd


@dataclass
class ParsedUploadFile:
    columns: list[str]
    column_types: dict[str, str]
    column_roles: dict[str, str]
    rows: list[dict]


def _sanitize_column_name(name: str, index: int) -> str:
    raw_name = str(name).strip() if name is not None and str(name).strip() else f"column_{index + 1}"
    sanitized = re.sub(r"[^\w]", "_", raw_name, flags=re.UNICODE)
    sanitized = re.sub(r"_+", "_", sanitized).strip("_")
    if not sanitized:
        sanitized = f"column_{index + 1}"
    if sanitized[0].isdigit():
        sanitized = f"col_{sanitized}"
    return sanitized[:48]


def _deduplicate_columns(columns: list[str]) -> list[str]:
    seen: dict[str, int] = {}
    result: list[str] = []
    for column in columns:
        count = seen.get(column, 0)
        if count == 0:
            result.append(column)
        else:
            suffix = f"_{count + 1}"
            trimmed = column[: max(1, 48 - len(suffix))]
            result.append(f"{trimmed}{suffix}")
        seen[column] = count + 1
    return result


def _infer_mysql_type(series: pd.Series) -> tuple[str, str]:
    if pd.api.types.is_bool_dtype(series):
        return "TINYINT", "dimension"
    if pd.api.types.is_integer_dtype(series):
        return "BIGINT", "measure"
    if pd.api.types.is_float_dtype(series):
        return "DOUBLE", "measure"
    if pd.api.types.is_datetime64_any_dtype(series):
        return "DATETIME", "dimension"

    non_null = series.dropna()
    if non_null.empty:
        return "VARCHAR(512)", "dimension"

    max_length = non_null.astype(str).map(len).max()
    if max_length > 512:
        return "TEXT", "dimension"
    return "VARCHAR(512)", "dimension"


def _read_dataframe(content: bytes, filename: str) -> pd.DataFrame:
    lower_name = filename.lower()
    if lower_name.endswith(".csv"):
        for encoding in ("utf-8-sig", "utf-8", "gbk"):
            try:
                return pd.read_csv(io.BytesIO(content), encoding=encoding)
            except UnicodeDecodeError:
                continue
        raise ValueError("CSV 文件编码无法识别，请使用 UTF-8 或 GBK 编码")
    if lower_name.endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(content))
    raise ValueError("仅支持 CSV、XLSX、XLS 格式文件")


def parse_upload_file(content: bytes, filename: str, max_rows: int) -> ParsedUploadFile:
    dataframe = _read_dataframe(content, filename)
    if dataframe.empty:
        raise ValueError("文件中没有可导入的数据")

    if len(dataframe) > max_rows:
        raise ValueError(f"数据行数超过限制，最多允许 {max_rows} 行")

    sanitized_columns = [
        _sanitize_column_name(column, index)
        for index, column in enumerate(dataframe.columns)
    ]
    sanitized_columns = _deduplicate_columns(sanitized_columns)
    dataframe.columns = sanitized_columns

    column_types: dict[str, str] = {}
    column_roles: dict[str, str] = {}
    for column in sanitized_columns:
        mysql_type, role = _infer_mysql_type(dataframe[column])
        column_types[column] = mysql_type
        column_roles[column] = role

    cleaned = dataframe.where(dataframe.notna(), None)
    rows = cleaned.to_dict(orient="records")
    for row in rows:
        for key, value in list(row.items()):
            if pd.isna(value):
                row[key] = None
            elif hasattr(value, "to_pydatetime"):
                row[key] = value.to_pydatetime()
            elif hasattr(value, "item"):
                try:
                    row[key] = value.item()
                except Exception:
                    row[key] = value

    return ParsedUploadFile(
        columns=sanitized_columns,
        column_types=column_types,
        column_roles=column_roles,
        rows=rows,
    )
