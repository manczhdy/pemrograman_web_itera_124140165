from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.product import (
    ProductCreateSchema,
    ProductSchema,
    ProductUpdateSchema,
)
from ..services.category import CategoryService
from ..services.product import ProductService


def _payload(request):
    try:
        return request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})


def _validate_category(dbsession, category_id):
    category = CategoryService.get_category_by_id(dbsession, category_id)
    if not category or not category.is_active:
        raise HTTPBadRequest(
            json={'errors': {'category_id': ['Category not found or inactive']}}
        )
    return category


@view_config(route_name='api_v1.products', request_method='GET', renderer='json')
def get_products(request):
    """Get all active products."""
    products = ProductService.get_all_products(request.dbsession)
    return ProductSchema(many=True).dump(products)


@view_config(route_name='api_v1.products', request_method='POST', renderer='json')
def create_product(request):
    """Create a new product."""
    payload = _payload(request)

    schema = ProductCreateSchema()
    try:
        product_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if ProductService.get_product_by_sku(request.dbsession, product_data['sku']):
        raise HTTPBadRequest(
            json={'errors': {'sku': ['Product with this SKU already exists']}}
        )

    _validate_category(request.dbsession, product_data['category_id'])

    product = ProductService.create_product(request.dbsession, product_data)
    request.response.status = 201
    return ProductSchema().dump(product)


@view_config(route_name='api_v1.product', request_method='GET', renderer='json')
def get_product(request):
    """Get product by ID."""
    product_id = int(request.matchdict['id'])
    product = ProductService.get_product_by_id(request.dbsession, product_id)
    if not product or not product.is_active:
        raise HTTPNotFound()
    return ProductSchema().dump(product)


@view_config(route_name='api_v1.product', request_method='PUT', renderer='json')
def update_product(request):
    """Update existing product (SKU tidak dapat diubah)."""
    product_id = int(request.matchdict['id'])
    product = ProductService.get_product_by_id(request.dbsession, product_id)
    if not product or not product.is_active:
        raise HTTPNotFound()

    payload = _payload(request)

    schema = ProductUpdateSchema()
    try:
        update_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if 'category_id' in update_data:
        _validate_category(request.dbsession, update_data['category_id'])

    updated_product = ProductService.update_product(
        request.dbsession,
        product,
        update_data,
    )
    return ProductSchema().dump(updated_product)


@view_config(route_name='api_v1.product', request_method='DELETE')
def delete_product(request):
    """Soft delete a product."""
    product_id = int(request.matchdict['id'])
    product = ProductService.get_product_by_id(request.dbsession, product_id)
    if not product or not product.is_active:
        raise HTTPNotFound()

    ProductService.delete_product(request.dbsession, product)
    return HTTPNoContent()
