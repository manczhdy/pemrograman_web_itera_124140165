"""Setup package untuk aplikasi Pyramid: category_product_api.

Aplikasi REST API manajemen kategori dan produk dengan
Pyramid + SQLAlchemy + Alembic + Marshmallow + PostgreSQL.
"""
import os

from setuptools import find_packages, setup

here = os.path.abspath(os.path.dirname(__file__))
readme_path = os.path.join(here, 'README.md')
try:
    with open(readme_path, encoding='utf-8') as f:
        long_description = f.read()
except OSError:
    long_description = ''

requires = [
    'plaster_pastedeploy',
    'pyramid',
    'pyramid_jinja2',
    'pyramid_debugtoolbar',
    'waitress',
    'alembic',
    'pyramid_tm',
    'pyramid_retry',
    'SQLAlchemy',
    'transaction',
    'zope.sqlalchemy',
    'psycopg2-binary',
    'python-dotenv',
    'marshmallow',
]

tests_require = [
    'WebTest',
    'pytest',
    'pytest-cov',
]

setup(
    name='category_product_api',
    version='0.0',
    description=(
        'REST API Manajemen Kategori dan Produk '
        '(Pyramid + SQLAlchemy + PostgreSQL)'
    ),
    long_description=long_description + '\n\n',
    classifiers=[
        'Programming Language :: Python',
        'Framework :: Pyramid',
        'Topic :: Internet :: WWW/HTTP',
        'Topic :: Internet :: WWW/HTTP :: WSGI :: Application',
    ],
    author='Dimas Alhamdy',
    author_email='',
    url='',
    keywords='web pyramid pylons',
    packages=find_packages(),
    include_package_data=True,
    zip_safe=False,
    extras_require={
        'testing': tests_require,
    },
    install_requires=requires,
    entry_points={
        'paste.app_factory': [
            'main = category_product_api:main',
        ],
        'console_scripts': [
            ('initialize_category_product_api_db = '
             'category_product_api.scripts.initialize_db:main'),
        ],
    },
)
