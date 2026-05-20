from fastapi import APIRouter, status
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from app.services.LocalLenseService import LocalLenseService

router = APIRouter()

class QueryInput(BaseModel):
    query: str

@router.post("/query", status_code=status.HTTP_200_OK)
def query_input(query_input: QueryInput):
    print(f"Query Input: {query_input}")
    try:
        localLenseService = LocalLenseService()
        response = localLenseService.orchestrator(query_input.query)
    except Exception as e:
        print(f"Query Error: {str(e)}")
        raise Exception(f"Query Error: {str(e)}")


    return JSONResponse({"message": "This is a query endpoint", "data": response, "status": "success"})


@router.post("/query/stream", status_code=status.HTTP_200_OK)
def query_stream(query_input: QueryInput):
    print(f"Stream Query Input: {query_input}")
    localLenseService = LocalLenseService()
    return StreamingResponse(
        localLenseService.stream_orchestrator(query_input.query), 
        media_type="text/event-stream"
    )