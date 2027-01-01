from fastapi import APIRouter,Depends,Query
from sqlalchemy.orm import Session
from app.auth.dep import get_current_user,requires_admin
from app.schemas.trip_schemas import TripCreate,TripResponse,TripUpdateroute,TripUpdateStatus,Tripsearsh,AdminTripListResponse
from app.database.database import get_db
from app.services.trip_service import create_trip,update_route_trip,update_status_admin_trip,update_status_trip,delete_trip,get_planned_trips_by_route,get_my_trips,get_all_trips_admin, get_trip_details_admin
from app.models.user import User
from typing import List
from app.enums.trip import TripStatus
from app.enums.route_enum import Governorate

trip_router = APIRouter(
    prefix="/trips",
    tags=["Trip"]
)

@trip_router.get("/admin", response_model=AdminTripListResponse)
def admin_get_trips(
    status: TripStatus | None = None,
    route_from: Governorate | None = None,
    route_to: Governorate | None = None,
    driver_id: int | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(requires_admin)
):
    return get_all_trips_admin(
        db,
        status=status,
        route_from=route_from,
        route_to=route_to,
        driver_id=driver_id,
        skip=skip,
        limit=limit
    )


@trip_router.get("/admin/{trip_id}", response_model=TripResponse)
def admin_get_trip_details(
    trip_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(requires_admin)
):
    return get_trip_details_admin(db, trip_id)

@trip_router.post("",response_model=TripResponse)
def create (data: TripCreate,db:Session =Depends(get_db),user: User = Depends(get_current_user) ):
    return create_trip(db,user,data)


@trip_router.put("/{trip_id}/route",response_model=TripResponse)
def update_route (trip_id: int,data: TripUpdateroute,db:Session =Depends(get_db),user: User = Depends(get_current_user)):
    return update_route_trip(db,user,trip_id,data)


@trip_router.put("/{trip_id}/status",response_model=TripResponse)
def update_status (trip_id: int,db:Session =Depends(get_db),user: User = Depends(get_current_user)):
    return update_status_trip(db,user,trip_id)

@trip_router.put("/{trip_id}/status/admin",response_model=TripResponse)
def update_status_admin (data:TripUpdateStatus,trip_id: int,db:Session =Depends(get_db),admin: User = Depends(requires_admin)):
    return update_status_admin_trip(db,trip_id,data)

@trip_router.delete("/{trip_id}",response_model=dict)
def delete (trip_id: int,user: User = Depends(get_current_user),db:Session =Depends(get_db)):
    return delete_trip(db,user,trip_id)

@trip_router.get("/all",response_model=List[TripResponse])
def get_by_route (data: Tripsearsh= Depends(),db:Session= Depends(get_db)):
    return get_planned_trips_by_route(db,data)

@trip_router.get("/driver",response_model=list[TripResponse])
def get_mine (user: User = Depends(get_current_user),db:Session= Depends(get_db)):
    return get_my_trips(db,user)
