from datetime import datetime

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base


class UploadFileMySQL(Base):
    __tablename__ = "upload_file"

    id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
        comment="文件编号",
    )
    original_name: Mapped[str | None] = mapped_column(
        String(256),
        comment="原始文件名",
    )
    table_name: Mapped[str | None] = mapped_column(
        String(128),
        comment="临时表名",
    )
    row_count: Mapped[int | None] = mapped_column(
        Integer,
        comment="数据行数",
    )
    column_count: Mapped[int | None] = mapped_column(
        Integer,
        comment="列数",
    )
    created_at: Mapped[datetime | None] = mapped_column(
        DateTime,
        comment="上传时间",
    )
