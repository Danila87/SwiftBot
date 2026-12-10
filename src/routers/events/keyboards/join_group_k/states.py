from aiogram.filters.state import State, StatesGroup  # type: ignore


class WelcomeKeyboard(StatesGroup):
    welcome_s = State()
    checkout_s = State()