from tortoise.models import Model
from tortoise import fields
from tortoise.contrib.pydantic import pydantic_model_creator
from pydantic import BaseModel

from tortoise.contrib.pydantic import pydantic_model_creator


class Product(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=40,nullable=False)
    quantity_in_stock = fields.FloatField(default=0)
    quantity_sold = fields.FloatField(default=0)
    unit_price = fields.FloatField(max_digits=8, decimal_places=2, default=0.00)
    revenue = fields.FloatField(max_digits=8, decimal_places=2, default=0.00)
    supplied_by = fields.ForeignKeyField('models.Supplier',
    related_name='goods_supplier')
    
    
class Supplier(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=20)
    email = fields.CharField(max_length=100)
    company = fields.CharField(max_length=20)
    phone = fields.CharField(max_length=15)
    
product_pydantic = pydantic_model_creator(Product,name="Product")
product_pydanticIn = pydantic_model_creator(Product,name="ProductIn",exclude_readonly=True)

supplier_pydantic = pydantic_model_creator(Supplier,name="Supplier")
supplier_pydanticIn = pydantic_model_creator(Supplier,name="SupplierIn",exclude_readonly=True)    