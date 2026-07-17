from pydantic import BaseModel





class ChartInferRequestSchema(BaseModel):

    columns: list[str]

    rows: list[dict]





class ChartInferResponseSchema(BaseModel):

    chartable: bool

    chart_type: str | None = None

    reason: str | None = None

    option: dict | None = None

