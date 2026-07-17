from fastapi import APIRouter, Depends, HTTPException



from app.api.dependencies import get_chart_service

from app.api.schemas.chart_schema import ChartInferRequestSchema, ChartInferResponseSchema

from app.services.chart_service import ChartService



chart_router = APIRouter()





@chart_router.post("/api/chart/infer", response_model=ChartInferResponseSchema)

async def infer_chart(

    body: ChartInferRequestSchema,

    chart_service: ChartService = Depends(get_chart_service),

):

    try:

        result = chart_service.infer_chart(columns=body.columns, rows=body.rows)

    except ValueError as e:

        raise HTTPException(status_code=400, detail=str(e)) from e



    return ChartInferResponseSchema(**result)

