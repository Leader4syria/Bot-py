import os
from app.database.database import get_session
from app.database.models import User, Category, Service, Order, create_db
from config import DATABASE_NAME

def seed_data():
    """
    Populates the database with some initial sample data for testing.
    """
    # Check if the database file exists, if not create it
    if not os.path.exists(DATABASE_NAME):
        print("Database not found, creating it...")
        create_db(DATABASE_NAME)

    session = get_session()

    try:
        # Check if data already exists to avoid duplication
        if session.query(Category).first():
            print("Data already exists. Seeding skipped.")
            return

        print("Seeding new data...")

        # === Create Categories ===
        cat1 = Category(name="خدمات التصميم")
        cat2 = Category(name="خدمات البرمجة")
        cat3 = Category(name="خدمات التسويق الرقمي")

        session.add_all([cat1, cat2, cat3])
        session.commit() # Commit to get the IDs for parent_id

        # --- Sub-categories for "خدمات التصميم" ---
        sub_cat1_1 = Category(name="تصميم الشعارات", parent_id=cat1.id)
        sub_cat1_2 = Category(name="تصميم الهوية البصرية", parent_id=cat1.id)

        # --- Sub-categories for "خدمات البرمجة" ---
        sub_cat2_1 = Category(name="تطوير المواقع", parent_id=cat2.id)
        sub_cat2_2 = Category(name="تطوير تطبيقات الموبايل", parent_id=cat2.id)

        session.add_all([sub_cat1_1, sub_cat1_2, sub_cat2_1, sub_cat2_2])
        session.commit()

        # === Create Services ===
        # Services for "تصميم الشعارات"
        service1 = Service(name="تصميم شعار احترافي", description="تصميم شعار فريد يعبر عن علامتك التجارية.", price=100.0, category_id=sub_cat1_1.id)

        # Services for "تطوير المواقع"
        service2 = Service(name="إنشاء موقع تعريفي (Landing Page)", description="صفحة هبوط جذابة لعرض خدماتك.", price=250.0, category_id=sub_cat2_1.id)
        service3 = Service(name="إنشاء متجر إلكتروني", description="متجر متكامل لعرض وبيع منتجاتك.", price=500.0, category_id=sub_cat2_1.id)

        # Service for "خدمات التسويق الرقمي" (a main category)
        service4 = Service(name="إدارة حملات إعلانية", description="إدارة حملاتك على جوجل وفيسبوك.", price=150.0, category_id=cat3.id)

        session.add_all([service1, service2, service3, service4])
        session.commit()

        print("Sample data has been added successfully.")

    except Exception as e:
        print(f"An error occurred: {e}")
        session.rollback()
    finally:
        session.close()


if __name__ == '__main__':
    seed_data()
