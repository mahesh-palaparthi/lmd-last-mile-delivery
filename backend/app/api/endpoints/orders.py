import csv
import io
from typing import Any, Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from pydantic import ValidationError
from sqlalchemy.orm import Session

from backend.app.db.session import get_db
from backend.app.db.models import OrderModel
from backend.app.schemas.order import OrderCreate, OrderUpdate, OrderResponse, OrderImportResponse
from backend.app.services.seed_data import DEFAULT_ORDERS

router = APIRouter()

@router.get("", response_model=List[OrderResponse])
def list_orders(
    search: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    query = db.query(OrderModel)
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (OrderModel.id.ilike(search_pattern)) |
            (OrderModel.customer_name.ilike(search_pattern)) |
            (OrderModel.address.ilike(search_pattern))
        )
    if status:
        query = query.filter(OrderModel.status == status)
    if priority:
        query = query.filter(OrderModel.priority == priority)
    return query.limit(limit).all()

@router.post("", response_model=OrderResponse, status_code=201)
def create_order(order_in: OrderCreate, db: Session = Depends(get_db)):
    # Validate unique ID
    existing = db.query(OrderModel).filter(OrderModel.id == order_in.id).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Order ID '{order_in.id}' already exists.")

    # Validate coordinates
    if not (-90.0 <= order_in.latitude <= 90.0 and -180.0 <= order_in.longitude <= 180.0):
        raise HTTPException(status_code=400, detail="Latitude or longitude out of geographic range.")

    # Validate time windows
    if order_in.time_window_start > order_in.time_window_end:
        raise HTTPException(status_code=400, detail="time_window_start cannot be greater than time_window_end.")

    db_order = OrderModel(**order_in.model_dump(), status="pending")
    db.add(db_order)
    db.commit()
    db.refresh(db_order)
    return db_order

@router.get("/{order_id}", response_model=OrderResponse)
def get_order(order_id: str, db: Session = Depends(get_db)):
    order = db.query(OrderModel).filter(OrderModel.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order

@router.put("/{order_id}", response_model=OrderResponse)
def update_order(order_id: str, order_in: OrderUpdate, db: Session = Depends(get_db)):
    order = db.query(OrderModel).filter(OrderModel.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    update_data = order_in.model_dump(exclude_unset=True)
    try:
        candidate = OrderCreate.model_validate({**OrderResponse.model_validate(order).model_dump(), **update_data})
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=exc.errors(include_context=False)) from exc
    if not (-90.0 <= candidate.latitude <= 90.0 and -180.0 <= candidate.longitude <= 180.0):
        raise HTTPException(status_code=400, detail="Latitude or longitude out of geographic range.")
    if candidate.time_window_start > candidate.time_window_end:
        raise HTTPException(status_code=400, detail="time_window_start cannot be greater than time_window_end.")

    for field, value in update_data.items():
        setattr(order, field, value)

    db.commit()
    db.refresh(order)
    return order

@router.delete("/{order_id}", status_code=204)
def delete_order(order_id: str, db: Session = Depends(get_db)):
    order = db.query(OrderModel).filter(OrderModel.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    db.delete(order)
    db.commit()
    return None

@router.post("/import-csv", response_model=OrderImportResponse)
async def import_orders_csv(file: UploadFile = File(...), db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Imports valid orders and reports every skipped CSV row."""
    content = await file.read()
    try:
        decoded = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="CSV file must be UTF-8 encoded.")

    reader = csv.DictReader(io.StringIO(decoded))
    if not reader.fieldnames or not ({"id", "order_id"} & set(reader.fieldnames)):
        raise HTTPException(status_code=400, detail="CSV must include an 'id' or 'order_id' column.")

    imported = []
    warnings = []
    
    for row_number, row in enumerate(reader, start=2):
        order_id = row.get("id") or row.get("order_id")
        if not order_id:
            warnings.append(f"Row {row_number}: missing order ID.")
            continue
        
        existing = db.query(OrderModel).filter(OrderModel.id == order_id).first()
        if existing:
            warnings.append(f"Row {row_number}: order ID '{order_id}' already exists; skipped.")
            continue

        try:
            validated_order = OrderCreate.model_validate({
                "id": order_id,
                "customer_name": row.get("customer_name") or "Valued Customer",
                "address": row.get("address") or "Delivery Address",
                "latitude": row.get("latitude", 0.0),
                "longitude": row.get("longitude", 0.0),
                "demand": row.get("demand", 1.0),
                "priority": row.get("priority") or "normal",
                "time_window_start": row.get("time_window_start", 0),
                "time_window_end": row.get("time_window_end", 480),
                "service_duration": row.get("service_duration", 10),
            })
            if not (-90.0 <= validated_order.latitude <= 90.0 and -180.0 <= validated_order.longitude <= 180.0):
                raise ValueError("Latitude or longitude out of geographic range.")
            if validated_order.time_window_start > validated_order.time_window_end:
                raise ValueError("time_window_start cannot be greater than time_window_end.")
        except (ValidationError, ValueError) as exc:
            details = (
                "; ".join(error["msg"] for error in exc.errors(include_context=False))
                if isinstance(exc, ValidationError)
                else str(exc)
            )
            warnings.append(f"Row {row_number} ({order_id}): {details}")
            continue

        new_order = OrderModel(**validated_order.model_dump(), status="pending")
        db.add(new_order)
        imported.append(new_order)

    db.commit()
    return {
        "orders": imported,
        "imported_count": len(imported),
        "skipped_count": len(warnings),
        "warnings": warnings,
    }

@router.post("/reset-defaults", response_model=List[OrderResponse])
def reset_default_orders(db: Session = Depends(get_db)):
    """Resets orders table to the default 30 realistic test orders."""
    db.query(OrderModel).delete()
    for o in DEFAULT_ORDERS:
        db.add(OrderModel(**o, status="pending"))
    db.commit()
    return db.query(OrderModel).all()
