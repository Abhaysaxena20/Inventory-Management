from fastapi import FastAPI

app = FastAPI()
from fastapi import FastAPI, APIRouter
protected_router = APIRouter()
from tortoise.contrib.fastapi import register_tortoise
from models import (supplier_pydantic, supplier_pydanticIn, Supplier)
from models import (product_pydantic,product_pydanticIn,Product)
from pydantic import BaseModel
from typing import List
from fastapi import BackgroundTasks, FastAPI
from fastapi_mail import ConnectionConfig, FastMail, MessageSchema, MessageType, NameEmail
from pydantic import BaseModel, EmailStr
from starlette.requests import Request
from starlette.responses import JSONResponse
from typing import List,ContextManager

from dotenv import dotenv_values
credentials = dotenv_values(".env")
#adding cors header
from fastapi.middleware.cors import CORSMiddleware
#adding cors urls
origins =[
    'http://localhost:3000'
]
#add apps middleware
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@protected_router.get("/supplier")
async def get_all_supplier():
    response = await supplier_pydantic.from_queryset(Supplier.all())
    return {"status": "OK", "data": response}

@app.get('/')
def index():
    return {'msg': 'go to /docs for api documentation'}

@app.post('/supplier')
async def add_supplier(supplier_info: supplier_pydanticIn):
    supplier_obj = await Supplier.create(**supplier_info.dict(exclude_unset=True))
    response = await supplier_pydantic.from_tortoise_orm(supplier_obj)
    return {'status': 'OK', 'data': response}

# @app.get('/supplier')
# async def get_all_supplier():
#     response = await supplier_pydantic.from_queryset(Supplier.all())
#     return {'status': 'OK', 'data': response}

@app.get('/supplier/{supplier_id}')
async def get_specific_supplier(supplier_id: int):
    response = await supplier_pydantic.from_queryset_single(
        Supplier.get(id=supplier_id)
    )
    return {'status': 'OK', 'data': response}

@app.put('/supplier/{supplier_id}')
async def update_supplier(supplier_id: int, update_info: supplier_pydanticIn):

    supplier = await Supplier.get(id=supplier_id)

    update_data = update_info.dict(exclude_unset=True)
    supplier.name = update_data['name']
    supplier.company = update_data['company']
    supplier.phone = update_data['phone']
    supplier.email = update_data['email']

    await supplier.save()

    response = await supplier_pydantic.from_tortoise_orm(supplier)

    return {'status': 'OK', 'data': response}

@app.delete('/supplier/{supplier_id}')
async def delete_supplier(supplier_id:int):
    await Supplier.get(id=supplier_id).delete()
    return {'status': 'OK'}

@protected_router.get("/product")
async def all_product():
    products = await product_pydantic.from_queryset(Product.all())
    return {
        "status": "OK",
        "data": products
    }
@app.post("/product/{supplier_id}")
async def add_product(supplier_id: int, products_details: product_pydanticIn):

    # get supplier
    supplier = await Supplier.get(id=supplier_id)

    # convert pydantic object to dictionary
    product = products_details.dict(exclude_unset=True)

    # calculate revenue
    quantity_sold = product.get("quantity_sold", 0)
    unit_price = product.get("unit_price", 0)

    product["revenue"] = quantity_sold * unit_price

    # create product
    product_obj = await Product.create(
        **product,
        supplied_by=supplier
    )

    # response
    response = await product_pydantic.from_tortoise_orm(product_obj)

    return {"status": "ok", "data": response}
  
# @app.get('/product')
# async def all_product():
#     response = await product_pydantic.from_queryset(Product.all())
#     return {'status': 'OK','data':response}
    
@app.get('/product/{id}')
async def specific_product(id:int):
    response = await product_pydantic.from_queryset_single(Product.get(id=id))
    return {'status': 'OK','data':response}

@app.put('/product/{id}')
async def update_product(id: int, update_info: product_pydanticIn):

    # get product from database
    product = await Product.get(id=id)

    # convert request body to dictionary
    update_data = update_info.dict(exclude_unset=True)

    # update fields safely (only if provided)
    if "name" in update_data:
        product.name = update_data["name"]

    if "quantity_in_stock" in update_data:
        product.quantity_in_stock = update_data["quantity_in_stock"]

    if "unit_price" in update_data:
        product.unit_price = update_data["unit_price"]

    if "quantity_sold" in update_data:
        product.quantity_sold = update_data["quantity_sold"]
     
    if "revenue" in update_data:
        # calculate revenue safely
        price = update_data.get("unit_price", product.unit_price)
        product.revenue = update_data["quantity_sold"] * price

    # save changes
    await product.save()

    # convert to response schema
    response = await product_pydantic.from_tortoise_orm(product)

    return {
        "status": "OK",
        "data": response
    }

@app.delete('/product/{id}')
async def delete_product(id: int):
    await Product.filter(id=id).delete()
    return {"status": "ok"}

class EmailSchema(BaseModel):
    email: List[NameEmail]  # Supports both "user@example.com" and "Name <user@example.com>" formats

class EmailContent(BaseModel):
    message : str
    subject : str
    
conf = ConnectionConfig(
    MAIL_USERNAME =credentials['EMAIL'],
    MAIL_PASSWORD = credentials['PASS'],
    MAIL_FROM = credentials['EMAIL'],
    MAIL_PORT = 465,
    MAIL_SERVER = "smtp.gmail.com",
    MAIL_STARTTLS = False,
    MAIL_SSL_TLS = True,
    USE_CREDENTIALS = True,
    VALIDATE_CERTS = True
)


from fastapi import HTTPException
from fastapi_mail import FastMail, MessageSchema, MessageType
from fastapi.responses import JSONResponse
from fastapi_mail.errors import ConnectionErrors


@app.post("/email/{product_id}")
async def send_email(product_id: int, content: EmailContent):

    # get product
    product = await Product.get_or_none(id=product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # fetch supplier (safe way in Tortoise ORM)
    await product.fetch_related("supplied_by")
    supplier = product.supplied_by

    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")

    if not supplier.email:
        raise HTTPException(status_code=400, detail="Supplier email missing")

    # email body
    html = f"""
    <h4>Abhay Saxena Business LTD</h4>
    <p>{content.subject}</p>
    <p>{content.message}</p>
    <h6>Best regards</h6>
    <h6>Abhay Saxena Business LTD</h6>
    """

    message = MessageSchema(
        subject=content.subject,
        recipients=[supplier.email],
        body=html,
        subtype=MessageType.html
    )

    try:
        fm = FastMail(conf)
        await fm.send_message(message)
    except ConnectionErrors:
        raise HTTPException(
            status_code=500,
            detail="Email authentication failed. Check SMTP username and password."
        )

    return {"status": "Email sent successfully"}

register_tortoise(
    app,
    db_url='sqlite://database.sqlite3',
    modules={"models": ["models"]},
    generate_schemas=True,
    add_exception_handlers=True
)
app.include_router(protected_router)