"""Schema validasi dan serialisasi untuk entitas Product."""
from marshmallow import Schema, fields, validate

from .category import CategorySchema


class ProductSchema(Schema):
    """Schema lengkap: dipakai untuk serialisasi response dan validasi POST."""

    id = fields.Integer(dump_only=True)
    name = fields.String(
        required=True,
        validate=validate.Length(min=2, max=100),
    )
    description = fields.String(
        validate=validate.Length(max=500),
        allow_none=True,
        load_default=None,
    )
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    sku = fields.String(
        required=True,
        validate=validate.Length(min=5, max=50),
    )
    is_active = fields.Boolean(load_default=True)
    category_id = fields.Integer(required=True)
    category = fields.Nested(CategorySchema, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class ProductCreateSchema(ProductSchema):
    """Schema untuk POST /api/v1/products."""


class ProductUpdateSchema(Schema):
    """Schema untuk PUT parsial /api/v1/products/{id}.

    Field ``sku`` sengaja tidak didefinisikan agar SKU tidak dapat diubah.
    """

    name = fields.String(validate=validate.Length(min=2, max=100))
    description = fields.String(
        validate=validate.Length(max=500),
        allow_none=True,
    )
    price = fields.Float(validate=validate.Range(min=0.01))
    is_active = fields.Boolean()
    category_id = fields.Integer()
