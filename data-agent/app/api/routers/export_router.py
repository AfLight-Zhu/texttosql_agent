from fastapi import APIRouter, Depends, HTTPException, Query
from starlette.responses import StreamingResponse

from app.api.dependencies import get_export_service
from app.api.schemas.export_schema import ExportQueryResultSchema
from app.services.export_service import ExportService

export_router = APIRouter()


@export_router.post("/api/export/query-result")
async def export_query_result(
    body: ExportQueryResultSchema,
    export_service: ExportService = Depends(get_export_service),
):
    try:
        content, filename, media_type = await export_service.export_query_result(
            columns=body.columns,
            rows=body.rows,
            export_format=body.format,
            filename=body.filename,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    return StreamingResponse(
        iter([content]),
        media_type=media_type,
        headers={"Content-Disposition": export_service.build_content_disposition(filename)},
    )


@export_router.get("/api/export/upload/{file_id}")
async def export_upload_file(
    file_id: str,
    format: str = Query("csv"),
    export_service: ExportService = Depends(get_export_service),
):
    try:
        content, filename, media_type = await export_service.export_upload_file(
            file_id=file_id,
            export_format=format,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    return StreamingResponse(
        iter([content]),
        media_type=media_type,
        headers={"Content-Disposition": export_service.build_content_disposition(filename)},
    )
