"""Seeding data awal Category & Product secara idempoten."""
import transaction
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy import engine_from_config

from ..models import get_database_url, get_session_factory, get_tm_session
from ..models.category import Category
from ..models.product import Product


SEED_CATEGORIES = [
    {
        'name': 'Elektronik',
        'description': 'Perangkat elektronik dan gadget.',
    },
    {
        'name': 'Aksesoris',
        'description': 'Aksesoris pendukung perangkat elektronik.',
    },
]

SEED_PRODUCTS = [
    {
        'name': 'Laptop Premium',
        'description': 'Laptop performa tinggi untuk produktivitas.',
        'price': 1299.99,
        'sku': 'LP1001',
        'category_name': 'Elektronik',
    },
    {
        'name': 'Smartphone Pro',
        'description': 'Smartphone model terbaru.',
        'price': 899.99,
        'sku': 'SP2002',
        'category_name': 'Elektronik',
    },
    {
        'name': 'Mouse Wireless',
        'description': 'Mouse nirkabel ergonomis.',
        'price': 25.50,
        'sku': 'MW3003',
        'category_name': 'Aksesoris',
    },
]


def main():
    config_uri = 'development.ini'
    setup_logging(config_uri)
    settings = get_appsettings(config_uri)
    settings['sqlalchemy.url'] = get_database_url()

    engine = engine_from_config(settings, 'sqlalchemy.')
    session_factory = get_session_factory(engine)

    with transaction.manager:
        dbsession = get_tm_session(session_factory, transaction.manager)

        categories = {}
        for data in SEED_CATEGORIES:
            category = (
                dbsession.query(Category)
                .filter(Category.name == data['name'])
                .first()
            )
            if category is None:
                category = Category(is_active=True, **data)
                dbsession.add(category)
                dbsession.flush()
            categories[data['name']] = category

        for data in SEED_PRODUCTS:
            existing = (
                dbsession.query(Product)
                .filter(Product.sku == data['sku'])
                .first()
            )
            if existing is None:
                product = Product(
                    name=data['name'],
                    description=data['description'],
                    price=data['price'],
                    sku=data['sku'],
                    is_active=True,
                    category=categories[data['category_name']],
                )
                dbsession.add(product)

    print('Seeding Category & Product selesai (idempoten).')


if __name__ == '__main__':
    main()
