from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.category import (
    CategoryCreateSchema,
    CategorySchema,
    CategoryUpdateSchema,
)
from ..services.category import CategoryService


def _payload(request):
    try:
        return request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})


@view_config(route_name='api_v1.categories', request_method='GET', renderer='json')
def get_categories(request):
    """Get all active categories."""
    categories = CategoryService.get_all_categories(request.dbsession)
    return CategorySchema(many=True).dump(categories)


@view_config(route_name='api_v1.categories', request_method='POST', renderer='json')
def create_category(request):
    """Create a new category."""
    payload = _payload(request)

    schema = CategoryCreateSchema()
    try:
        category_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if CategoryService.get_category_by_name(request.dbsession, category_data['name']):
        raise HTTPBadRequest(
            json={'errors': {'name': ['Category with this name already exists']}}
        )

    category = CategoryService.create_category(request.dbsession, category_data)
    request.response.status = 201
    return CategorySchema().dump(category)


@view_config(route_name='api_v1.category', request_method='GET', renderer='json')
def get_category(request):
    """Get category by ID."""
    category_id = int(request.matchdict['id'])
    category = CategoryService.get_category_by_id(request.dbsession, category_id)
    if not category or not category.is_active:
        raise HTTPNotFound()
    return CategorySchema().dump(category)


@view_config(route_name='api_v1.category', request_method='PUT', renderer='json')
def update_category(request):
    """Update existing category."""
    category_id = int(request.matchdict['id'])
    category = CategoryService.get_category_by_id(request.dbsession, category_id)
    if not category or not category.is_active:
        raise HTTPNotFound()

    payload = _payload(request)

    schema = CategoryUpdateSchema()
    try:
        update_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    new_name = update_data.get('name')
    if new_name is not None:
        existing = CategoryService.get_category_by_name(request.dbsession, new_name)
        if existing and existing.id != category.id:
            raise HTTPBadRequest(
                json={'errors': {'name': ['Category with this name already exists']}}
            )

    updated_category = CategoryService.update_category(
        request.dbsession,
        category,
        update_data,
    )
    return CategorySchema().dump(updated_category)


@view_config(route_name='api_v1.category', request_method='DELETE')
def delete_category(request):
    """Soft delete a category beserta produknya."""
    category_id = int(request.matchdict['id'])
    category = CategoryService.get_category_by_id(request.dbsession, category_id)
    if not category or not category.is_active:
        raise HTTPNotFound()

    CategoryService.delete_category(request.dbsession, category)
    return HTTPNoContent()
