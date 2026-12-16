from aiogram import Router, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from keyboards import main_markup
from database import Database
from project_types import States

start = Router()

@start.message(CommandStart())
async def process(message: types.Message, state: FSMContext):
    database: Database = Database.get_instance()
    await database.create_user_if_not_exists(message.from_user.id)

    await state.set_state(States.in_menu)
    await message.answer(f"Greetings, {message.from_user.first_name}", reply_markup=main_markup)