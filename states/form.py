from aiogram.fsm.state import State, StatesGroup   

class JoinRequestForm(StatesGroup):
    start = State()
