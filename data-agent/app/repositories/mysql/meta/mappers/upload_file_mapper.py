from dataclasses import asdict

from app.entities.upload_file import UploadFile
from app.models.upload_file_mysql import UploadFileMySQL


class UploadFileMapper:
    @staticmethod
    def to_entity(upload_file_mysql: UploadFileMySQL) -> UploadFile:
        return UploadFile(
            id=upload_file_mysql.id,
            original_name=upload_file_mysql.original_name,
            table_name=upload_file_mysql.table_name,
            row_count=upload_file_mysql.row_count,
            column_count=upload_file_mysql.column_count,
            created_at=upload_file_mysql.created_at,
        )

    @staticmethod
    def to_model(upload_file: UploadFile) -> UploadFileMySQL:
        return UploadFileMySQL(**asdict(upload_file))
