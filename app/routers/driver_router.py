from fastapi import APIRouter,Depends,Query
from app.services.driver_service import update_mode_driver,update_area_driver,get_all_drivers_admin,get_driver_details_admin
from app.schemas.driver_schemas import DriverResponse,DriverModeUpdate,OperatingArea,AdminDriverListResponse
from app.database.database import get_db
from sqlalchemy.orm import Session
from app.auth.dep import get_current_user,requires_admin
from app.models.user import User
from app.enums.driver_modes import DrivingMode
from app.enums.route_enum import Governorate

driver_router = APIRouter(
    prefix="/drivers",
    tags=["Driver"]
)

@driver_router.put("/mode", response_model=DriverResponse)
def update_mode(
    data: DriverModeUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return update_mode_driver(db, user, data)

@driver_router.put("/area",response_model=DriverResponse)
def update_area (data:OperatingArea ,user:User = Depends(get_current_user),db : Session = Depends(get_db)) :
    return update_area_driver(db,user,data)

@driver_router.get(
    "/admin",
    response_model=AdminDriverListResponse
)
def get_all_drivers(
    mode: DrivingMode | None = None,
    area: Governorate | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(requires_admin)
):
    return get_all_drivers_admin(
        db=db,
        mode=mode,
        area=area,
        skip=skip,
        limit=limit
    )

@driver_router.get(
    "/admin/{driver_id}",
    response_model=DriverResponse
)
def get_driver_details(
    driver_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(requires_admin)
):
    return get_driver_details_admin(
        db=db,
        driver_id=driver_id
    )
