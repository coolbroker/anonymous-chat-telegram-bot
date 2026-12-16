from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

main_markup = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="Search")]
])

stop_button = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Stop")]])
