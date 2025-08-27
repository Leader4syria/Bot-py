from .main import bot
from app.database.database import get_session
from app.database.models import User, Service, Category, Order
from .keyboards import create_category_keyboard, create_service_keyboard, create_admin_keyboard
from .utils import admin_required
from config import ADMIN_ID

@bot.message_handler(commands=['start'])
def send_welcome(message):
    """
    Handles the /start command.
    Welcomes the user and saves them to the database if they are new.
    """
    session = get_session()
    try:
        # Check if user exists
        user = session.query(User).filter_by(telegram_id=message.from_user.id).first()

        if not user:
            # Add new user to the database
            new_user = User(
                telegram_id=message.from_user.id,
                first_name=message.from_user.first_name,
                username=message.from_user.username
            )
            session.add(new_user)
            session.commit()

            welcome_msg = f"مرحباً بك يا {message.from_user.first_name} في بوت الخدمات! يسعدنا انضمامك."
        else:
            welcome_msg = f"أهلاً بعودتك يا {message.from_user.first_name}!"

        bot.reply_to(message, welcome_msg)

    except Exception as e:
        print(f"Error in send_welcome: {e}")
        bot.reply_to(message, "حدث خطأ ما، يرجى المحاولة مرة أخرى.")
        session.rollback()
    finally:
        session.close()


@bot.message_handler(commands=['help'])
def send_help(message):
    """
    Handles the /help command.
    """
    help_text = (
        "مرحباً! أنا بوت لتقديم الخدمات.\n"
        "يمكنك استخدام الأوامر التالية:\n"
        "/start - لبدء المحادثة وتسجيلك في البوت.\n"
        "/store - لعرض قائمة الخدمات المتاحة.\n"
        "/help - لعرض هذه الرسالة."
    )
    bot.reply_to(message, help_text)


@bot.message_handler(commands=['store'])
def show_store(message):
    """
    Displays the main store menu.
    """
    keyboard = create_category_keyboard()
    bot.send_message(message.chat.id, "🛒 المتجر\n\nاختر إحدى الفئات الرئيسية:", reply_markup=keyboard)




# =============================================================================
# Admin Panel Handlers
# =============================================================================

@bot.message_handler(commands=['admin'])
@admin_required
def show_admin_panel(message):
    """
    Displays the main admin panel.
    """
    keyboard = create_admin_keyboard()
    bot.send_message(message.chat.id, "🔐 لوحة تحكم المسؤول", reply_markup=keyboard)


def handle_admin_callbacks(call):
    """
    Handles callbacks related to the admin panel.
    This function is called from the main callback_handler.
    """
    session = get_session()
    try:
        action = call.data.split(':')[1] # e.g., admin:stats -> stats

        if action == 'stats':
            user_count = session.query(User).count()
            order_count = session.query(Order).count()
            service_count = session.query(Service).count()

            stats_text = (
                f"📊 *إحصائيات البوت*\n\n"
                f"👥 إجمالي المستخدمين: {user_count}\n"
                f"🛍️ إجمالي الطلبات: {order_count}\n"
                f"🛠️ إجمالي الخدمات: {service_count}"
            )
            keyboard = InlineKeyboardMarkup()
            keyboard.add(InlineKeyboardButton("⬅️ رجوع إلى لوحة التحكم", callback_data="admin:back_to_main"))
            bot.edit_message_text(stats_text, call.message.chat.id, call.message.message_id, reply_markup=keyboard, parse_mode='Markdown')

        elif action == 'orders':
            orders = session.query(Order).order_by(Order.created_at.desc()).limit(5).all()
            orders_text = "🛍️ *آخر 5 طلبات:*\n\n"
            if not orders:
                orders_text += "لا توجد طلبات حاليًا."
            else:
                for o in orders:
                    orders_text += f"- طلب #{o.id} | الحالة: `{o.status}`\n"

            keyboard = InlineKeyboardMarkup()
            keyboard.add(InlineKeyboardButton("⬅️ رجوع إلى لوحة التحكم", callback_data="admin:back_to_main"))
            bot.edit_message_text(orders_text, call.message.chat.id, call.message.message_id, reply_markup=keyboard, parse_mode='Markdown')

        elif action == 'users':
            users = session.query(User).order_by(User.created_at.desc()).limit(5).all()
            users_text = "👥 *آخر 5 مستخدمين مسجلين:*\n\n"
            if not users:
                users_text += "لا يوجد مستخدمون حاليًا."
            else:
                for u in users:
                    users_text += f"- {u.first_name} (@{u.username}) | ID: `{u.telegram_id}`\n"

            keyboard = InlineKeyboardMarkup()
            keyboard.add(InlineKeyboardButton("⬅️ رجوع إلى لوحة التحكم", callback_data="admin:back_to_main"))
            bot.edit_message_text(users_text, call.message.chat.id, call.message.message_id, reply_markup=keyboard, parse_mode='Markdown')

        elif action == 'back_to_main':
            keyboard = create_admin_keyboard()
            bot.edit_message_text("🔐 لوحة تحكم المسؤول", call.message.chat.id, call.message.message_id, reply_markup=keyboard)

    except Exception as e:
        print(f"Error in admin callback handler: {e}")
    finally:
        session.close()


# This is a modification of the main callback handler to route admin actions
@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    """
    Handles all callback queries from inline keyboards.
    Routes admin callbacks to a separate function.
    """
    if call.data.startswith('admin:'):
        handle_admin_callbacks(call)
        return

    session = get_session()
    try:
        # Acknowledge the callback
        bot.answer_callback_query(call.id)

        # e.g., "navigate_cat:1" or "view_service:5"
        action, value = call.data.split(':') if ':' in call.data else (call.data, None)

        if action == "navigate_cat":
            category_id = int(value)
            keyboard = create_category_keyboard(category_id)
            category = session.query(Category).get(category_id)
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=f"📁 {category.name}\n\nاختر فئة فرعية أو خدمة:",
                reply_markup=keyboard
            )
        elif action == "back_to_root":
            keyboard = create_category_keyboard()
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text="🛒 المتجر\n\nاختر إحدى الفئات الرئيسية:",
                reply_markup=keyboard
            )
        elif action == "view_service":
            service_id = int(value)
            service = session.query(Service).get(service_id)

            text = (
                f"🛠️ *{service.name}*\n\n"
                f"*الوصف:* {service.description}\n\n"
                f"*السعر:* ${service.price:.2f}"
            )

            keyboard = create_service_keyboard(service.id, service.category_id)
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=text,
                reply_markup=keyboard,
                parse_mode='Markdown'
            )
        elif action == "order_service":
            service_id = int(value)
            user = session.query(User).filter_by(telegram_id=call.from_user.id).one()
            service = session.query(Service).get(service_id)

            # Create new order
            new_order = Order(
                user_id=user.id,
                service_id=service.id,
                status='pending'
            )
            session.add(new_order)
            session.commit()

            # Confirmation message to user
            user_msg = (
                f"✅ تم استلام طلبك بنجاح!\n\n"
                f"الخدمة: {service.name}\n"
                f"رقم الطلب: #{new_order.id}\n\n"
                f"سنتواصل معك قريبًا."
            )
            bot.send_message(call.message.chat.id, user_msg)

            # Notification to admin
            admin_msg = (
                f"🔔 طلب جديد!\n\n"
                f"رقم الطلب: #{new_order.id}\n"
                f"الخدمة: {service.name}\n"
                f"السعر: ${service.price:.2f}\n"
                f"المستخدم: {user.first_name} (@{user.username})\n"
                f"معرف المستخدم: {user.telegram_id}"
            )
            bot.send_message(ADMIN_ID, admin_msg)

            # Go back to the category view after ordering
            keyboard = create_category_keyboard(service.category_id)
            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=f"📁 {service.category.name}\n\nتم تقديم طلبك. اختر خدمة أخرى أو ارجع.",
                reply_markup=keyboard
            )

    except Exception as e:
        print(f"Error in callback_handler: {e}")
    finally:
        session.close()
