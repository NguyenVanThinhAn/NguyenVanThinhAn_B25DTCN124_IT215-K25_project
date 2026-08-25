from sqlalchemy.orm import Session
from sqlalchemy import text

from fastapi import FastAPI, Depends, status, HTTPException,Request
from fastapi.responses import JSONResponse

from app.schemas.__init__ import BaseResponse

from app.models.__init__ import *
from app.db.database import get_db,Base,engine

from app.services import test
from app.routers.__init__ import router_list

import app.core.logger

Base.metadata.create_all(bind=engine)

app = FastAPI(swagger_ui_parameters={"persistAuthorization": True})

for v in router_list:
    app.include_router(v.router)

@app.get("/")
def test_db(request: Request, db: Session = Depends(get_db)):
    try:
        db.query(text("SELECT 1"))

        response = BaseResponse.create(
            status.HTTP_200_OK,
            "Đã tìm thấy database",
            None,
            None,
            None,
            request.url.path
        )
        
        return response
    except:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy database"
        )

@app.post("/tests")
def test_add(request: Request, db: Session = Depends(get_db)):
    test.add_random_data(db)
    response = BaseResponse.create(
        status.HTTP_201_CREATED,
        "Đã test thành công",
        None,
        None,
        None,
        request.url.path
    )
    
    return response

@app.exception_handler(HTTPException)
def excp_handler(request: Request, exc: HTTPException):
    response = BaseResponse.create(
        exc.status_code,
        "Failed",
        None,
        exc.detail,
        None,
        request.url.path
    )

    return JSONResponse(
        status_code=response["status_code"],
        content=response
    )


@app.exception_handler(Exception)
def excp_handler(request: Request, exc: Exception):
    response = BaseResponse.create(
        status.HTTP_500_INTERNAL_SERVER_ERROR,
        None,
        None,
        str(exc),
        None,
        request.url.path
    )

    return JSONResponse(
        status_code=response["status_code"],
        content=response
    )