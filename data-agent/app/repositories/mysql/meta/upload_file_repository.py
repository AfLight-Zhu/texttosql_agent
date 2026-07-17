from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.entities.upload_file import UploadFile
from app.models.upload_file_mysql import UploadFileMySQL
from app.repositories.mysql.meta.mappers.upload_file_mapper import UploadFileMapper


class UploadFileRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, upload_file: UploadFile):
        self.session.add(UploadFileMapper.to_model(upload_file))

    async def list_by_original_name(self, original_name: str) -> list[UploadFile]:
        result = await self.session.execute(
            select(UploadFileMySQL).where(UploadFileMySQL.original_name == original_name)
        )
        return [UploadFileMapper.to_entity(row) for row in result.scalars().all()]

    async def delete_by_original_name(self, original_name: str):
        result = await self.session.execute(
            select(UploadFileMySQL).where(UploadFileMySQL.original_name == original_name)
        )
        for row in result.scalars().all():
            await self.session.delete(row)

    async def list_all(self) -> list[UploadFile]:
        result = await self.session.execute(
            select(UploadFileMySQL).order_by(UploadFileMySQL.created_at.desc())
        )
        return [UploadFileMapper.to_entity(row) for row in result.scalars().all()]

    async def get_by_id(self, file_id: str) -> UploadFile | None:
        result = await self.session.get(UploadFileMySQL, file_id)
        if result:
            return UploadFileMapper.to_entity(result)
        return None
