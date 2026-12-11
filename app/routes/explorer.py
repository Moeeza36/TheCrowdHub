from fastapi import APIRouter, HTTPException

from app.services.query_service import (
    list_customers,
    list_events,
    query_catalog,
    run_query,
)

router = APIRouter()


@router.get("/events")
def all_events():
    return list_events()


@router.get("/customers")
def customers():
    return list_customers()


@router.get("/queries")
def queries():
    return query_catalog()


@router.get("/queries/{query_id}")
def run(query_id: str):
    result = run_query(query_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Query not found")

    return result
