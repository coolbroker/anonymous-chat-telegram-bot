from dataclasses import dataclass

from aiogram.fsm.state import State, StatesGroup

@dataclass
class User:
    user_id: int
    state: str
    current_conversational_id: int | None

class States(StatesGroup):
    in_menu = State()
    conversation = State()