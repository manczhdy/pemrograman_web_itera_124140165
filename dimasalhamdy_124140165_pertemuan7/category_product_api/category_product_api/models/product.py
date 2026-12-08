from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Product(BaseModel):
    """Model for products."""

    __tablename__ = 'products'

    name = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False)
    sku = Column(String(50), unique=True, nullable=False)
    is_active = Column(Boolean, default=True)
    category_id = Column(
        Integer,
        ForeignKey('categories.id'),
        nullable=False,
        index=True,
    )

    # Banyak produk dimiliki oleh satu kategori (many-to-one).
    category = relationship('Category', back_populates='products')

    def __repr__(self):
        return f"<Product(name='{self.name}', sku='{self.sku}')>"
