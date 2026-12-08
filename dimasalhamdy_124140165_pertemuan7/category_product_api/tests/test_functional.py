def test_products_endpoint_is_reachable(testapp):
    res = testapp.get('/api/v1/products', status=200)
    assert res.json == []


def test_cors_preflight(testapp):
    res = testapp.options('/api/v1/products', status=200)
    assert res.headers['Access-Control-Allow-Origin'] == '*'
    assert 'PUT' in res.headers['Access-Control-Allow-Methods']
