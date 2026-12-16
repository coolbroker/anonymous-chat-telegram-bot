import asyncio
from random import shuffle

from aiogram import Router, F, types, Bot
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.base import StorageKey

from database import Database
from keyboards import stop_button
from project_types import States, User

search = Router()

@search.message(F.text == "Search")
async def process(message: types.Message, state: FSMContext, bot: Bot):
    print(f"searching initialized on {message.from_user.first_name}")
    db: Database = Database.get_instance()

    await db.change_state(message.from_user.id, "search")

    searching_message = await message.answer("Searching...")

    available_users = []

    not_found = True
    while not_found:
        searching_users = await db.get_searching_users()

        if len(searching_users) < 2:
            await asyncio.sleep(3)
            continue
        else:
            available_users.extend(searching_users)
            not_found = False

    for user in available_users:
        if user.user_id == message.from_user.id:
            available_users.remove(user)

    shuffle(available_users)
    conversation_user = available_users[0]

    await db.set_conversation(conversation_user.user_id, message.from_user.id)

    key = StorageKey(bot.id, conversation_user.user_id, conversation_user.user_id)
    other_fsm_context = FSMContext(storage=state.storage, key=key)

    await other_fsm_context.set_state(States.conversation)
    await state.set_state(States.conversation)

    await searching_message.delete()

    await message.answer("Found! Discuss.", reply_markup=stop_button)
    await bot.send_message(conversation_user.user_id, "Found! Discuss.", reply_markup=stop_button)
    print("Found partner")