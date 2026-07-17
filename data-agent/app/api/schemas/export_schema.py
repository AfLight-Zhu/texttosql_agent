from pydantic import BaseModel


class ExportQueryResultSchema(BaseModel):
    columns: list[str]
    rows: list[dict]
    format: str = "csv"
    filename: str | None = None
