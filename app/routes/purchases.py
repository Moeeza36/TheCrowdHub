from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from mysql.connector import Error

from app.services.purchase_service import purchase_tickets


router = APIRouter()


class PurchaseRequest(BaseModel):
    user_id: int = Field(gt=0)
    ticket_type_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    payment_method: str = Field(min_length=1)


@router.post("/purchase")
def create_purchase(request: PurchaseRequest):
    try:
        result = purchase_tickets(
            request.user_id,
            request.ticket_type_id,
            request.quantity,
            request.payment_method
        )

        return {
            "message": "Purchase successful",
            "purchase": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Error as error:
        raise HTTPException(
            status_code=400 if error.sqlstate == "45000" else 500,
            detail=str(error) if error.sqlstate == "45000"
            else "Database operation failed"
        )