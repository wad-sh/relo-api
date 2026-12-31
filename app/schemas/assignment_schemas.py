from pydantic import BaseModel, ConfigDict
from app.enums.assignment import AssignmentStatus
from app.enums.order import OrderStatus, OrderType
from app.enums.route_enum import Governorate
from datetime import datetime


class OrderSummary(BaseModel):
    type: OrderType
    operating_area: Governorate | None = None
    route_from: Governorate | None = None
    route_to: Governorate | None = None
    address_receive: str
    address_delivery: str
    description: str
    delivery_fee: int
    status: OrderStatus

    model_config = ConfigDict(from_attributes=True)


class AssignmentResponse(BaseModel):
    id: int
    order_id: int
    driver_id: int
    status: AssignmentStatus
    created_at: datetime
    responded_at: datetime | None = None
    order: OrderSummary

    model_config = ConfigDict(from_attributes=True)