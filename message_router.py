from aiogram import Router, types, Bot, F

from database import Database

from keyboards import stop_button
from project_types import States

message_router = Router()

@message_router.message(States.conversation, F.text != "Stop")
async def route_message(message: types.Message, bot: Bot):
    db: Database = Database.get_instance()

    userdata = await db.get_user_data(message.from_user.id)
    user_conversation_partner_id = userdata.current_conversational_id

    print(f"Routed from {message.from_user.first_name} to id {user_conversation_partner_id}")

    if message.text:
        await bot.send_message(user_conversation_partner_id, message.text, reply_markup=stop_button)
    if message.sticker:
        await bot.send_sticker(user_conversation_partner_id, message.sticker.file_id, reply_markup=stop_button)