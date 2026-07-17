from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class UploadTableRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_table(self, table_name: str, column_types: dict[str, str]):
        columns_def = ", ".join(
            f"`{column_name}` {column_type}"
            for column_name, column_type in column_types.items()
        )
        sql = f"CREATE TABLE `{table_name}` ({columns_def})"
        await self.session.execute(text(sql))

    async def insert_rows(
        self,
        table_name: str,
        columns: list[str],
        rows: list[dict],
        batch_size: int = 500,
    ):
        if not rows:
            return

        column_list = ", ".join(f"`{column}`" for column in columns)
        placeholders = ", ".join(f":{column}" for column in columns)
        sql = f"INSERT INTO `{table_name}` ({column_list}) VALUES ({placeholders})"

        for index in range(0, len(rows), batch_size):
            batch = rows[index: index + batch_size]
            for row in batch:
                params = {column: row.get(column) for column in columns}
                await self.session.execute(text(sql), params)

    async def drop_table(self, table_name: str):
        await self.session.execute(text(f"DROP TABLE IF EXISTS `{table_name}`"))

    async def fetch_all_rows(self, table_name: str) -> list[dict]:
        result = await self.session.execute(text(f"SELECT * FROM `{table_name}`"))
        return [dict(row._mapping) for row in result.fetchall()]
