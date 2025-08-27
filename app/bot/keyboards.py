from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from app.database.database import get_session
from app.database.models import Category, Service

def create_category_keyboard(category_id=None):
    """
    Creates an inline keyboard for a given category ID.
    - If category_id is None, it shows the main categories.
    - If category_id is provided, it shows its subcategories and services.
    """
    keyboard = InlineKeyboardMarkup()
    session = get_session()

    try:
        # Get subcategories of the current category_id
        subcategories = session.query(Category).filter_by(parent_id=category_id).all()
        for cat in subcategories:
            button = InlineKeyboardButton(text=f"📁 {cat.name}", callback_data=f"navigate_cat:{cat.id}")
            keyboard.add(button)

        # Get services in the current category_id
        services = session.query(Service).filter_by(category_id=category_id).all()
        for serv in services:
            button = InlineKeyboardButton(text=f"🛠️ {serv.name}", callback_data=f"view_service:{serv.id}")
            keyboard.add(button)

        # Add a "Back" button if not in the root category
        if category_id is not None:
            current_category = session.query(Category).filter_by(id=category_id).one()
            if current_category.parent_id is not None:
                # Back to parent category
                back_button = InlineKeyboardButton(text="⬅️ رجوع", callback_data=f"navigate_cat:{current_category.parent_id}")
            else:
                # Back to root
                back_button = InlineKeyboardButton(text="⬅️ رجوع إلى القائمة الرئيسية", callback_data="back_to_root")
            keyboard.add(back_button)

    except Exception as e:
        print(f"Error creating keyboard: {e}")
    finally:
        session.close()

    return keyboard

def create_service_keyboard(service_id, category_id):
    """
    Creates a keyboard for the service view, with a "Back" button.
    """
    keyboard = InlineKeyboardMarkup()
    # Button to order the service (to be implemented later)
    order_button = InlineKeyboardButton(text="🛒 طلب الخدمة", callback_data=f"order_service:{service_id}")
    # Button to go back to the category listing
    back_button = InlineKeyboardButton(text="⬅️ رجوع", callback_data=f"navigate_cat:{category_id}")
    keyboard.add(order_button)
    keyboard.add(back_button)
    return keyboard

def create_admin_keyboard():
    """
    Creates the main inline keyboard for the admin panel.
    """
    keyboard = InlineKeyboardMarkup(row_width=2)
    stats_button = InlineKeyboardButton(text="📊 الإحصائيات", callback_data="admin:stats")
    orders_button = InlineKeyboardButton(text="🛍️ الطلبات", callback_data="admin:orders")
    users_button = InlineKeyboardButton(text="👥 المستخدمون", callback_data="admin:users")
    # manage_store_button = InlineKeyboardButton(text="⚙️ إدارة المتجر", callback_data="admin:store")

    keyboard.add(stats_button, orders_button, users_button)
    return keyboard
