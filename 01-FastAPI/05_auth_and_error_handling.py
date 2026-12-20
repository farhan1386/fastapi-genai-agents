from typing import Annotated
from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from fastapi.responses import JSONResponse

app = FastAPI(title="Auth & Error Handling API")

VALID_API_KEY = "sk-secret-123"


class InsufficientCreditsError(Exception):
    def __init__(self, required: int) -> None:
        self.required = required


@app.exception_handler(InsufficientCreditsError)
def handle_credit_error(request: Request, exc: InsufficientCreditsError) -> JSONResponse:
    return JSONResponse(
        status_code=status.HTTP_402_PAYMENT_REQUIRED,
        content={"error": "Not enough credits", "required_credits": exc.required},
    )


def verify_api_key(x_api_key: Annotated[str | None, Header()] = None) -> str:
    if x_api_key != VALID_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing x-api-key header",
        )
    return x_api_key


@app.get("/secret-data", dependencies=[Depends(verify_api_key)])
def get_secret_data() -> dict:
    return {"message": "Access granted!", "secret_code": "ALPHA-99"}


@app.post("/generate-report")
def generate_report(credits: int = 0) -> dict:
    if credits < 5:
        raise InsufficientCreditsError(required=5)
    return {"status": "Report generated!", "remaining_credits": credits - 5}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)