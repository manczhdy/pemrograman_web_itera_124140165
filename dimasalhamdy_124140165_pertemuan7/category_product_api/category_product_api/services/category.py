"""Service layer untuk logika bisnis Category."""
from typing import List, Optional

from ..models.category import Category


class CategoryService:
    """Service for category operations."""

    @staticmethod
    def get_all_categories(dbsession) -> List[Category]:
        """Get all active categories."""
        return (
            dbsession.query(Category)
            .filter(Category.is_active.is_(True))
            .order_by(Category.id)
            .all()
        )

    @staticmethod
    def get_category_by_id(dbsession, category_id: int) -> Optional[Category]:
        """Get category by ID (termasuk yang sudah soft-deleted)."""
        return dbsession.get(Category, category_id)

    @staticmethod
    def get_category_by_name(dbsession, name: str) -> Optional[Category]:
        """Get category by name (termasuk yang sudah soft-deleted)."""
        return dbsession.query(Category).filter(Category.name == name).first()

    @staticmethod
    def create_category(dbsession, category_data: dict) -> Category:
        """Create a new category."""
        category = Category(**category_data)
        dbsession.add(category)
        dbsession.flush()
        return category

    @staticmethod
    def update_category(dbsession, category: Category, update_data: dict) -> Category:
        """Update existing category."""
        for field, value in update_data.items():
            setattr(category, field, value)

        # Menonaktifkan kategori lewat PUT juga menonaktifkan produknya,
        # sama seperti perilaku DELETE (soft delete berantai).
        if update_data.get('is_active') is False:
            for product in category.products:
                product.is_active = False

        dbsession.add(category)
        dbsession.flush()
        return category

    @staticmethod
    def delete_category(dbsession, category: Category) -> None:
        """Soft delete a category beserta seluruh produk di dalamnya."""
        category.is_active = False
        for product in category.products:
            product.is_active = False
        dbsession.add(category)
        dbsession.flush()
