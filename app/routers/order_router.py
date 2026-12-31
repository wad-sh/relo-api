from fastapi import APIRouter,Depends
from app.enums.order import OrderStatus
from sqlalchemy.orm import Session
from app.auth.dep import get_current_user,requires_admin
from app.schemas.order_schemas import (
    OrderCreate,
    OrderUpdate,
    OrderUpdateStatus,
    OrderResponse,
    AdminOrderResponse
)

from app.services.order_service import (
    update_order,
    make_order_avilable,
    update_status_admin_order,
    update_status_order,
    cancel_order,
    create_order,
    get_my_orders_customer,
    get_my_orders_driver,
    get_all_orders_admin,
    get_order_details
)
from app.models.user import User
from typing import List
from app.database.database import get_db


order_router = APIRouter(
    prefix="/orders",
    tags=["Order"]
)

@order_router.post("",response_model=OrderResponse)
def create (data:OrderCreate,user:User =Depends(get_current_user)  ,db:Session=Depends(get_db)):
    return create_order(db,user,data)

@order_router.put("/{order_id}",response_model=OrderResponse)
def update (data:OrderUpdate,order_id:int,user:User =Depends(get_current_user)  ,db:Session=Depends(get_db)):
    return update_order(db,order_id,user,data)

@order_router.put("/{order_id}/status",response_model=OrderResponse)
def update_status (order_id:int,user:User =Depends(get_current_user)  ,db:Session=Depends(get_db)):
    return update_status_order(db,order_id,user)

@order_router.put("/{order_id}/status/admin",response_model=OrderResponse)
def update_status_admin (data:OrderUpdateStatus,order_id:int,admin:User = Depends(requires_admin),db:Session=Depends(get_db)):
    return update_status_admin_order(db,order_id,data,admin)

@order_router.put("/{order_id}/cancel",response_model=dict)
def cancel (order_id:int,user:User =Depends(get_current_user)  ,db:Session=Depends(get_db)):
    return cancel_order(db,user,order_id)

@order_router.get("/admin", response_model=List[AdminOrderResponse])
def get_all_orders(
    status: OrderStatus | None = None,
    order_id: int | None = None,
    admin: User = Depends(requires_admin),
    db: Session = Depends(get_db)
):
    return get_all_orders_admin(db, status, order_id)

@order_router.get("/customer",response_model=List[OrderResponse])
def get_for_customer (user:User =Depends(get_current_user)  ,db:Session=Depends(get_db)):
    return get_my_orders_customer(db,user)

@order_router.get("/driver",response_model=List[OrderResponse])
def get_for_driver (user:User =Depends(get_current_user)  ,db:Session=Depends(get_db)):
    return get_my_orders_driver(db,user)

@order_router.put("/{order_id}/make-avilable",response_model=dict)
def make_avilable (order_id:int,user:User =Depends(get_current_user)  ,db:Session=Depends(get_db)):
    return make_order_avilable(db,user,order_id)

@order_router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_order_details(db, user, order_id)