from app.models.driver import Driver
from app.schemas.driver_schemas import DriverModeUpdate,OperatingArea
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.user import User
from fastapi import HTTPException
from app.models.trip import Trip
from app.enums.trip import TripStatus
from app.models.order import Order
from app.enums.order import OrderStatus
from app.services.user_service import exist_user
from app.enums.driver_modes import DrivingMode as Mode
from app.enums.user_enum import UserEnum
from app.enums.route_enum import Governorate





def update_mode_driver(
    db: Session,
    user: User,
    data: DriverModeUpdate
):
    valid_update(db, user)


    if data.mode == user.driver.mode and data.operating_area == user.driver.local_operating_area :
        raise HTTPException(
            status_code=400,
            detail="your informations already like that"
        )

    final_mode = data.mode
    final_area = data.operating_area

    if final_mode in [Mode.LOCAL, Mode.FLEXIBLE]:
        if final_area is None:
            raise HTTPException(
                status_code=400,
                detail="operating area is required for local or flexible mode"
            )

    elif final_mode == Mode.TRIP:
        final_area = None

    user.driver.mode = final_mode
    user.driver.local_operating_area = final_area

    db.commit()
    db.refresh(user)

    return  {
    "id": user.id,
    "username": user.username,
    "email": user.email,
    "phone_number": user.phone_number,
    "role": user.role,
    "mode": user.driver.mode,
    "local_operating_area": user.driver.local_operating_area
}


def update_area_driver (db: Session,user: User ,data : OperatingArea) : 
    valid_area_update(db,user)
    if data.area == user.driver.local_operating_area :
          raise HTTPException(
                status_code= 400,
                detail= "no change"
          )
    
    user.driver.local_operating_area = data.area
    db.commit()
    db.refresh(user)
    return  {
    "id": user.id,
    "username": user.username,
    "email": user.email,
    "phone_number": user.phone_number,
    "role": user.role,
    "mode": user.driver.mode,
    "local_operating_area": user.driver.local_operating_area}
          

def valid_update (db: Session, user:User) :
    valid_driver(db,user)

    has_trips = db.query(Trip).filter(Trip.driver_id == user.id, or_( 
        Trip.status == TripStatus.PLANNED , Trip.status == TripStatus.ACTIVE
    )).first()

    if has_trips is not None :
            raise HTTPException(
                status_code= 409,
                detail="you have trips planned or active"
            )

    
    has_orders = db.query(Order).filter(
    Order.driver_id == user.id,
    Order.status.in_([OrderStatus.ACCEPTED, OrderStatus.IN_TRANSIT])).first()

    if has_orders is not None :
            raise HTTPException(
                status_code= 409,
                detail="you have active orders as a driver"
            )

def valid_area_update (db: Session,user: User) :
    valid_update(db,user)
    if user.driver.mode not in [Mode.LOCAL,Mode.FLEXIBLE] :
        raise HTTPException(
             status_code=400,
             detail="mode should be local or flexible to change area"
        )

def valid_driver (db: Session,user: User) :
    exist_user(db,user.id)
    is_driver = db.query(Driver).filter(Driver.id == user.id).first()
    if is_driver is None :
        raise HTTPException(
            status_code=403,
            detail="you are not a driver"
        )

def get_all_drivers_admin(
    db: Session,
    mode: Mode | None = None,
    area: Governorate | None = None,
    skip: int = 0,
    limit: int = 20
):
    query = (
    db.query(Driver)
    .join(User, Driver.id == User.id)
    .filter(User.role == UserEnum.Driver)
        )

    if mode is not None:
        query = query.filter(Driver.mode == mode)

    if area is not None:
        query = query.filter(
            Driver.local_operating_area == area
        )

    total = query.count()

    drivers = (
        query
        .order_by(Driver.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    items = [
        {
            "id": driver.id,
            "username": driver.user.username,
            "email": driver.user.email,
            "phone_number": driver.user.phone_number,
            "role": driver.user.role,
            "mode": driver.mode,
            "local_operating_area": driver.local_operating_area
        }
        for driver in drivers
    ]

    return {
        "items": items,
        "total": total,
        "skip": skip,
        "limit": limit,
        "has_next": skip + len(items) < total
    }

def get_driver_details_admin(
    db: Session,
    driver_id: int
):
    driver = (
        db.query(Driver)
        .join(User, Driver.id == User.id)
        .filter(
            Driver.id == driver_id,
            User.role == UserEnum.Driver
        )
        .first()
    )

    if driver is None:
        raise HTTPException(
            status_code=404,
            detail="driver not found"
        )

    return {
        "id": driver.id,
        "username": driver.user.username,
        "email": driver.user.email,
        "phone_number": driver.user.phone_number,
        "role": driver.user.role,
        "mode": driver.mode,
        "local_operating_area": driver.local_operating_area
    }