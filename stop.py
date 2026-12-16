from aiogram import Router, types, F, Bot
from aiogram.fsm.storage.base import StorageKey
from aiogram.fsm.context import FSMContext

from project_types import States
from database import Database
from keyboards import main_markup

stop = Router()

@stop.message(States.conversation, F.text == "Stop")
async def process(message: types.Message, state: FSMContext, bot: Bot):
    db: Database = Database.get_instance()

    conversation_user = await db.get_conversation_partner(message.from_user.id)

    await db.end_conversation(message.from_user.id)

    key = StorageKey(bot.id, conversation_user.user_id, conversation_user.user_id)

    other_fsm_context = FSMContext(storage=state.storage, key=key)

    await other_fsm_context.set_state(States.in_menu)
    await state.set_state(States.in_menu)

    await bot.send_message(conversation_user.user_id, "Your partner stopped conversation.", reply_markup=main_markup)
    await message.answer(text="You stopped conversation.", reply_markup=main_markup)