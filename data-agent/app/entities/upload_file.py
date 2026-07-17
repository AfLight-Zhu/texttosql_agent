from dataclasses import dataclass
from datetime import datetime


@dataclass
class UploadFile:
    id: str
    original_name: str
    table_name: str
    row_count: int
    column_count: int
    created_at: datetime
