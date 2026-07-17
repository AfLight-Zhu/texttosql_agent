import io
from urllib.parse import quote

import pandas as pd

from app.repositories.mysql.dw.upload_table_repository import UploadTableRepository
from app.repositories.mysql.meta.upload_file_repository import UploadFileRepository

SUPPORTED_FORMATS = {"csv", "xlsx"}
MEDIA_TYPES = {
    "csv": "text/csv; charset=utf-8",
    "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


class ExportService:
    def __init__(
        self,
        upload_file_repository: UploadFileRepository,
        upload_table_repository: UploadTableRepository,
    ):
        self.upload_file_repository = upload_file_repository
        self.upload_table_repository = upload_table_repository

    def _validate_format(self, export_format: str) -> str:
        normalized = export_format.lower().strip()
        if normalized not in SUPPORTED_FORMATS:
            raise ValueError(
                f"不支持的导出格式，仅支持: {', '.join(sorted(SUPPORTED_FORMATS))}"
            )
        return normalized

    def _rows_to_bytes(
        self,
        columns: list[str],
        rows: list[dict],
        export_format: str,
    ) -> bytes:
        dataframe = pd.DataFrame(rows, columns=columns if columns else None)
        buffer = io.BytesIO()
        if export_format == "csv":
            dataframe.to_csv(buffer, index=False, encoding="utf-8-sig")
        else:
            dataframe.to_excel(buffer, index=False, engine="openpyxl")
        return buffer.getvalue()

    def build_filename(self, base_name: str, export_format: str) -> str:
        stem = base_name.rsplit(".", 1)[0] if "." in base_name else base_name
        return f"{stem}.{export_format}"

    def build_content_disposition(self, filename: str) -> str:
        encoded = quote(filename)
        return f"attachment; filename*=UTF-8''{encoded}"

    async def export_query_result(
        self,
        columns: list[str],
        rows: list[dict],
        export_format: str,
        filename: str | None = None,
    ) -> tuple[bytes, str, str]:
        export_format = self._validate_format(export_format)
        if not rows:
            raise ValueError("没有可导出的数据")

        content = self._rows_to_bytes(columns, rows, export_format)
        resolved_name = self.build_filename(filename or "query_result", export_format)
        media_type = MEDIA_TYPES[export_format]
        return content, resolved_name, media_type

    async def export_upload_file(
        self,
        file_id: str,
        export_format: str,
    ) -> tuple[bytes, str, str]:
        export_format = self._validate_format(export_format)
        upload_file = await self.upload_file_repository.get_by_id(file_id)
        if not upload_file:
            raise ValueError("文件不存在")

        rows = await self.upload_table_repository.fetch_all_rows(upload_file.table_name)
        if not rows:
            raise ValueError("没有可导出的数据")

        columns = list(rows[0].keys())
        content = self._rows_to_bytes(columns, rows, export_format)
        filename = self.build_filename(upload_file.original_name, export_format)
        media_type = MEDIA_TYPES[export_format]
        return content, filename, media_type
