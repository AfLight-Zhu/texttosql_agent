import asyncio

from sqlalchemy import text

from app.clients.es_client_manager import es_client_manager
from app.clients.mysql_client_manager import dw_mysql_client_manager, meta_mysql_client_manager
from app.clients.qdrant_client_manager import qdrant_client_manager
from app.repositories.es.value_es_repository import ValueESRepository
from app.repositories.mysql.dw.dw_mysql_repository import DWMySQLRepository
from app.repositories.mysql.meta.meta_mysql_repository import MetaMySQLRepository
from app.repositories.qdrant.column_qdrant_repository import ColumnQdrantRepository


async def main():
    meta_mysql_client_manager.init()
    dw_mysql_client_manager.init()
    qdrant_client_manager.init()
    es_client_manager.init()

    cleaned: list[str] = []

    async with (
        meta_mysql_client_manager.session_factory() as meta_session,
        dw_mysql_client_manager.session_factory() as dw_session,
    ):
        meta_mysql_repository = MetaMySQLRepository(meta_session)
        dw_mysql_repository = DWMySQLRepository(dw_session)
        column_qdrant_repository = ColumnQdrantRepository(qdrant_client_manager.client)
        value_es_repository = ValueESRepository(es_client_manager.client)

        result = await meta_session.execute(
            text("SELECT id FROM table_info WHERE id LIKE 'upload_%'")
        )
        upload_table_ids = [row.id for row in result.fetchall()]

        for table_id in upload_table_ids:
            if await dw_mysql_repository.table_exists(table_id):
                continue

            await meta_mysql_repository.delete_table_metadata(table_id)
            await column_qdrant_repository.delete_by_table_id(table_id)
            await value_es_repository.delete_by_table_id(table_id)
            cleaned.append(table_id)

        await meta_session.commit()

    await meta_mysql_client_manager.close()
    await dw_mysql_client_manager.close()
    await qdrant_client_manager.close()
    await es_client_manager.close()

    if cleaned:
        print(f"已清理失效上传表元数据: {', '.join(cleaned)}")
    else:
        print("未发现需要清理的失效上传表元数据")


if __name__ == "__main__":
    asyncio.run(main())
