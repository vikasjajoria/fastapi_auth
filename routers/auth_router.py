from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from database import get_db
from models import User
from schemas import RegisterSchema, LoginSchema
from auth import hash_password, verify_password, create_access_token
from fastapi import HTTPException
from fastapi.templating import Jinja2Templates

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

templates = Jinja2Templates(directory="templates")

#register page get
@router.get("/register")
def register_page(request: Request):

    success = request.query_params.get("success")

    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={
            "success": success
        }
    )


# send user data for registration
@router.post("/register")
def register_user(
    username: str = Form(...),
    email: str = Form(...),
    phone_number: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
): 
    user = RegisterSchema(
        username=username,
        email=email,
        phone_number=phone_number,
        password=password
    )
    
    existing_user = db.query(User).filter(
        User.username == user.username,
        User.email == user.email
    ).first()

    if existing_user:
        return RedirectResponse(
            url="/auth/register?success=0",
            status_code=303
        )
    
    hashed_password = hash_password(user.password)

    new_user = User(
        username = user.username,
        email = user.email,
        phone_number = user.phone_number,
        password = hashed_password
    )

    db.add(new_user)
    db.commit()

    return RedirectResponse(
        url= "/auth/register?success=1",
        status_code=303
    ) 


# login page
@router.get("/login", response_class=HTMLResponse)
def login_page(request:Request):

    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


# data post for login 
@router.post("/login")
def login(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
): 
    user = LoginSchema(
        username=username,
        password=password
    )
    
    db_user = db.query(User).filter(
        User.username == user.username
    ).first()

    if not db_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid username"
        )
    
    if not verify_password(
        user.password,
        db_user.password
    ):
        
        raise HTTPException(
            status_code=401,
            detail = "Invalid password"
        )
    
    access_token = create_access_token(
        data={"sub": db_user.username}
    )

    response = RedirectResponse(
        url="/auth/dashboard",
        status_code=303
    )

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True
    )

    return response



#
@router.get("/logout")
def logout():

    response = RedirectResponse(
        url="/auth/login",
        status_code=303
    )

    response.delete_cookie("access_token")

    return response


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(
    request: Request
):

    token = request.cookies.get("access_token")

    if not token:
        return RedirectResponse(
            url="/auth/login",
            status_code=303
        )

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "username": "Admin"
        }
    )