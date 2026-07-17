from pydantic import BaseModel


class UploadResponseSchema(BaseModel):
    file_id: str
    original_name: str
    table_name: str
    row_count: int
    column_count: int
    columns: list[str]
    preview: list[dict]


class UploadFileItemSchema(BaseModel):
    file_id: str
    original_name: str
    table_name: str
    row_count: int
    column_count: int
    created_at: str | None = None
