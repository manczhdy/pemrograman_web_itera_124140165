"""Schema validasi dan serialisasi untuk entitas Category."""
from marshmallow import Schema, fields, validate


class CategorySchema(Schema):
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
    is_active = fields.Boolean(load_default=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class CategoryCreateSchema(CategorySchema):
    """Schema untuk POST /api/v1/categories."""


class CategoryUpdateSchema(Schema):
    """Schema untuk PUT parsial /api/v1/categories/{id}."""

    name = fields.String(validate=validate.Length(min=2, max=100))
    description = fields.String(
        validate=validate.Length(max=500),
        allow_none=True,
    )
    is_active = fields.Boolean()
