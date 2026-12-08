from category_product_api.models.category import Category
from category_product_api.models.product import Product


def _create_category(testapp, name='Elektronik'):
    return testapp.post_json(
        '/api/v1/categories',
        {'name': name},
        status=201,
    ).json


def test_product_model_defaults(dbsession):
    """Model Product: id otomatis, timestamp, is_active default True."""
    category = Category(name='Elektronik')
    dbsession.add(category)
    dbsession.flush()

    product = Product(
        name='Test Product',
        price=10.99,
        sku='TEST123',
        category_id=category.id,
    )
    dbsession.add(product)
    dbsession.flush()

    assert product.id is not None
    assert product.created_at is not None
    assert product.is_active is True
    assert product.category.id == category.id


def test_create_product_with_relation(testapp):
    category = _create_category(testapp)
    res = testapp.post_json(
        '/api/v1/products',
        {
            'name': 'Laptop Premium',
            'description': 'Laptop performa tinggi',
            'price': 1299.99,
            'sku': 'LP1001',
            'category_id': category['id'],
        },
        status=201,
    )
    assert res.json['id'] is not None
    assert res.json['sku'] == 'LP1001'
    assert res.json['category']['id'] == category['id']
    assert res.json['category']['name'] == 'Elektronik'


def test_create_product_validation_error(testapp):
    category = _create_category(testapp)
    res = testapp.post_json(
        '/api/v1/products',
        {
            'name': 'X',
            'price': 0,
            'sku': 'AB',
            'category_id': category['id'],
        },
        status=400,
    )
    assert 'name' in res.json['errors']
    assert 'price' in res.json['errors']
    assert 'sku' in res.json['errors']


def test_create_product_duplicate_sku(testapp):
    category = _create_category(testapp)
    payload = {
        'name': 'Laptop Premium',
        'price': 1299.99,
        'sku': 'LP1001',
        'category_id': category['id'],
    }
    testapp.post_json('/api/v1/products', payload, status=201)
    res = testapp.post_json('/api/v1/products', payload, status=400)
    assert res.json['errors']['sku']


def test_create_product_invalid_category(testapp):
    res = testapp.post_json(
        '/api/v1/products',
        {
            'name': 'Laptop Premium',
            'price': 1299.99,
            'sku': 'LP1001',
            'category_id': 9999,
        },
        status=400,
    )
    assert res.json['errors']['category_id']


def test_get_all_products(testapp):
    category = _create_category(testapp)
    testapp.post_json(
        '/api/v1/products',
        {
            'name': 'Laptop Premium',
            'price': 1299.99,
            'sku': 'LP1001',
            'category_id': category['id'],
        },
        status=201,
    )
    res = testapp.get('/api/v1/products', status=200)
    assert len(res.json) == 1
    assert res.json[0]['name'] == 'Laptop Premium'


def test_get_product_detail_and_not_found(testapp):
    category = _create_category(testapp)
    created = testapp.post_json(
        '/api/v1/products',
        {
            'name': 'Laptop Premium',
            'price': 1299.99,
            'sku': 'LP1001',
            'category_id': category['id'],
        },
        status=201,
    ).json

    res = testapp.get(f"/api/v1/products/{created['id']}", status=200)
    assert res.json['sku'] == 'LP1001'

    testapp.get('/api/v1/products/9999', status=404)


def test_update_product_cannot_change_sku(testapp):
    category = _create_category(testapp)
    created = testapp.post_json(
        '/api/v1/products',
        {
            'name': 'Laptop Premium',
            'price': 1299.99,
            'sku': 'LP1001',
            'category_id': category['id'],
        },
        status=201,
    ).json

    res = testapp.put_json(
        f"/api/v1/products/{created['id']}",
        {'name': 'Laptop Pro', 'price': 1499.99},
        status=200,
    )
    assert res.json['name'] == 'Laptop Pro'
    assert res.json['price'] == 1499.99
    assert res.json['sku'] == 'LP1001'

    # Field sku tidak ada di ProductUpdateSchema -> ditolak 400.
    res = testapp.put_json(
        f"/api/v1/products/{created['id']}",
        {'sku': 'NEWSKU1'},
        status=400,
    )
    assert 'sku' in res.json['errors']


def test_delete_product_soft_delete(testapp, dbsession):
    category = _create_category(testapp)
    created = testapp.post_json(
        '/api/v1/products',
        {
            'name': 'Laptop Premium',
            'price': 1299.99,
            'sku': 'LP1001',
            'category_id': category['id'],
        },
        status=201,
    ).json

    testapp.delete(f"/api/v1/products/{created['id']}", status=204)
    testapp.get(f"/api/v1/products/{created['id']}", status=404)

    product = dbsession.get(Product, created['id'])
    assert product is not None
    assert product.is_active is False


def test_delete_category_soft_deletes_products(testapp):
    category = _create_category(testapp)
    created = testapp.post_json(
        '/api/v1/products',
        {
            'name': 'Laptop Premium',
            'price': 1299.99,
            'sku': 'LP1001',
            'category_id': category['id'],
        },
        status=201,
    ).json

    testapp.delete(f"/api/v1/categories/{category['id']}", status=204)
    testapp.get(f"/api/v1/products/{created['id']}", status=404)
