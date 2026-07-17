import re
import uuid
from datetime import datetime
from pathlib import Path

from app.conf.app_config import app_config
from app.core.log import logger
from app.entities.column_info import ColumnInfo
from app.entities.upload_file import UploadFile
from app.repositories.mysql.dw.upload_table_repository import UploadTableRepository
from app.repositories.mysql.meta.upload_file_repository import UploadFileRepository
from app.services.file_parser import parse_upload_file
from app.services.meta_knowledge_service import MetaKnowledgeService


class UploadService:
    def __init__(
        self,
        upload_table_repository: UploadTableRepository,
        upload_file_repository: UploadFileRepository,
        meta_knowledge_service: MetaKnowledgeService,
    ):
        self.upload_table_repository = upload_table_repository
        self.upload_file_repository = upload_file_repository
        self.meta_knowledge_service = meta_knowledge_service

    def _build_table_name(self, filename: str) -> str:
        stem = Path(filename).stem
        sanitized = re.sub(r"[^\w]", "_", stem, flags=re.UNICODE)
        sanitized = re.sub(r"_+", "_", sanitized).strip("_")
        if not sanitized:
            raise ValueError("无效的文件名，无法生成表名")
        if sanitized[0].isdigit():
            sanitized = f"t_{sanitized}"
        return sanitized[:64]

    def _validate_file(self, filename: str, content: bytes):
        extension = Path(filename).suffix.lower()
        allowed_extensions = [ext.lower() for ext in app_config.upload.allowed_extensions]
        if extension not in allowed_extensions:
            raise ValueError(f"不支持的文件格式，仅支持: {', '.join(allowed_extensions)}")

        max_size = app_config.upload.max_file_size_mb * 1024 * 1024
        if len(content) > max_size:
            raise ValueError(f"文件大小超过限制，最大 {app_config.upload.max_file_size_mb} MB")

    def _build_column_infos(
        self,
        table_name: str,
        parsed_file,
    ) -> list[ColumnInfo]:
        column_infos: list[ColumnInfo] = []
        for column in parsed_file.columns:
            examples = [
                row[column]
                for row in parsed_file.rows[:10]
                if row.get(column) is not None
            ]
            column_infos.append(
                ColumnInfo(
                    id=f"{table_name}.{column}",
                    name=column,
                    type=parsed_file.column_types[column],
                    role=parsed_file.column_roles[column],
                    examples=examples,
                    description=f"上传文件字段 {column}",
                    alias=[],
                    table_id=table_name,
                )
            )
        return column_infos

    async def _cleanup_previous_uploads(self, filename: str, table_name: str):
        previous_uploads = await self.upload_file_repository.list_by_original_name(filename)
        for previous_upload in previous_uploads:
            if previous_upload.table_name == table_name:
                continue
            await self.upload_table_repository.drop_table(previous_upload.table_name)
            await self.meta_knowledge_service.cleanup_upload_table_metadata(
                previous_upload.table_name
            )
            logger.info(
                f"清理历史上传表: {previous_upload.table_name} ({previous_upload.original_name})"
            )

        await self.upload_file_repository.delete_by_original_name(filename)
        if previous_uploads:
            await self.upload_file_repository.session.commit()
            await self.upload_table_repository.session.commit()

    async def upload(self, filename: str, content: bytes) -> dict:
        self._validate_file(filename, content)
        parsed_file = parse_upload_file(
            content,
            filename,
            app_config.upload.max_rows,
        )

        file_id = uuid.uuid4().hex
        table_name = self._build_table_name(filename)

        try:
            await self._cleanup_previous_uploads(filename, table_name)

            await self.upload_table_repository.drop_table(table_name)
            await self.upload_table_repository.create_table(
                table_name,
                parsed_file.column_types,
            )
            await self.upload_table_repository.insert_rows(
                table_name,
                parsed_file.columns,
                parsed_file.rows,
            )
            await self.upload_table_repository.session.commit()

            column_infos = self._build_column_infos(table_name, parsed_file)
            await self.meta_knowledge_service.register_upload_table(
                table_name,
                filename,
                column_infos,
            )

            upload_file = UploadFile(
                id=file_id,
                original_name=filename,
                table_name=table_name,
                row_count=len(parsed_file.rows),
                column_count=len(parsed_file.columns),
                created_at=datetime.now(),
            )
            await self.upload_file_repository.save(upload_file)
            await self.upload_file_repository.session.commit()

            logger.info(f"文件上传成功: {filename} -> {table_name}")

            preview_rows = parsed_file.rows[:5]
            return {
                "file_id": file_id,
                "original_name": filename,
                "table_name": table_name,
                "row_count": len(parsed_file.rows),
                "column_count": len(parsed_file.columns),
                "columns": parsed_file.columns,
                "preview": preview_rows,
            }
        except Exception:
            await self.upload_table_repository.drop_table(table_name)
            raise

    async def list_files(self) -> list[dict]:
        upload_files = await self.upload_file_repository.list_all()
        return [
            {
                "file_id": upload_file.id,
                "original_name": upload_file.original_name,
                "table_name": upload_file.table_name,
                "row_count": upload_file.row_count,
                "column_count": upload_file.column_count,
                "created_at": upload_file.created_at.isoformat()
                if upload_file.created_at
                else None,
            }
            for upload_file in upload_files
        ]
