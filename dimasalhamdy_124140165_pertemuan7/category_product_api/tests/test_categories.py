from category_product_api.models.category import Category


def test_category_model_defaults(dbsession):
    """Model Category: id otomatis, timestamp, dan is_active default True."""
    category = Category(name='Elektronik', description='Gadget')
    dbsession.add(category)
    dbsession.flush()

    assert category.id is not None
    assert category.created_at is not None
    assert category.updated_at is not None
    assert category.is_active is True


def test_create_category(testapp):
    res = testapp.post_json(
        '/api/v1/categories',
        {'name': 'Elektronik', 'description': 'Perangkat elektronik'},
        status=201,
    )
    assert res.json['id'] is not None
    assert res.json['name'] == 'Elektronik'
    assert res.json['is_active'] is True
    assert res.json['created_at'] is not None


def test_create_category_validation_error(testapp):
    res = testapp.post_json(
        '/api/v1/categories',
        {'name': 'A'},
        status=400,
    )
    assert 'name' in res.json['errors']


def test_create_category_duplicate_name(testapp):
    testapp.post_json('/api/v1/categories', {'name': 'Elektronik'}, status=201)
    res = testapp.post_json(
        '/api/v1/categories',
        {'name': 'Elektronik'},
        status=400,
    )
    assert res.json['errors']['name']


def test_get_all_categories(testapp):
    testapp.post_json('/api/v1/categories', {'name': 'Elektronik'}, status=201)
    testapp.post_json('/api/v1/categories', {'name': 'Aksesoris'}, status=201)

    res = testapp.get('/api/v1/categories', status=200)
    names = [item['name'] for item in res.json]
    assert names == ['Elektronik', 'Aksesoris']


def test_get_category_detail(testapp):
    created = testapp.post_json(
        '/api/v1/categories', {'name': 'Elektronik'}, status=201
    ).json
    res = testapp.get(f"/api/v1/categories/{created['id']}", status=200)
    assert res.json['name'] == 'Elektronik'


def test_get_category_detail_not_found(testapp):
    res = testapp.get('/api/v1/categories/9999', status=404)
    assert res.status_code == 404


def test_update_category(testapp):
    created = testapp.post_json(
        '/api/v1/categories', {'name': 'Elektronik'}, status=201
    ).json
    res = testapp.put_json(
        f"/api/v1/categories/{created['id']}",
        {'name': 'Elektronik & Gadget', 'description': 'Diperbarui'},
        status=200,
    )
    assert res.json['name'] == 'Elektronik & Gadget'
    assert res.json['description'] == 'Diperbarui'


def test_delete_category_soft_delete(testapp, dbsession):
    created = testapp.post_json(
        '/api/v1/categories', {'name': 'Elektronik'}, status=201
    ).json

    testapp.delete(f"/api/v1/categories/{created['id']}", status=204)
    testapp.get(f"/api/v1/categories/{created['id']}", status=404)

    category = dbsession.get(Category, created['id'])
    assert category is not None
    assert category.is_active is False
