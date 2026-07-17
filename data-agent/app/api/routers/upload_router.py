from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.api.dependencies import get_upload_service
from app.api.schemas.upload_schema import UploadFileItemSchema, UploadResponseSchema
from app.services.upload_service import UploadService

upload_router = APIRouter()


@upload_router.post("/api/upload", response_model=UploadResponseSchema)
async def upload_file(
    file: UploadFile = File(...),
    upload_service: UploadService = Depends(get_upload_service),
):
    content = await file.read()
    try:
        return await upload_service.upload(file.filename, content)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传失败: {e}") from e


@upload_router.get("/api/upload", response_model=list[UploadFileItemSchema])
async def list_upload_files(
    upload_service: UploadService = Depends(get_upload_service),
):
    return await upload_service.list_files()
