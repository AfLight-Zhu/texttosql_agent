import asyncio

from sqlalchemy import text

from app.clients.mysql_client_manager import meta_mysql_client_manager

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS upload_file (
    id VARCHAR(64) PRIMARY KEY COMMENT '文件编号',
    original_name VARCHAR(256) COMMENT '原始文件名',
    table_name VARCHAR(128) COMMENT '临时表名',
    row_count INT COMMENT '数据行数',
    column_count INT COMMENT '列数',
    created_at DATETIME COMMENT '上传时间'
)
"""


async def main():
    meta_mysql_client_manager.init()
    async with meta_mysql_client_manager.session_factory() as session:
        await session.execute(text(CREATE_TABLE_SQL))
        await session.commit()
    print("upload_file table ready")


if __name__ == "__main__":
    asyncio.run(main())
