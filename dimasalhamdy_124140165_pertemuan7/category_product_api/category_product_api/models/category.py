from sqlalchemy import Boolean, Column, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Category(BaseModel):
    """Model for product categories."""

    __tablename__ = 'categories'

    name = Column(String(100), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True)

    # Satu kategori memiliki banyak produk (one-to-many).
    products = relationship(
        'Product',
        back_populates='category',
    )

    def __repr__(self):
        return f"<Category(name='{self.name}')>"
