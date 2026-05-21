from aiogram import types

kb = types.ReplyKeyboardMarkup(resize_keyboard=True, keyboard=[
    [types.KeyboardButton(text='Записаться на шиномонтаж🛠')],
    [types.KeyboardButton(text='Связаться с администратором✉')],
    [types.KeyboardButton(text='Удалить запись❌')]
])
confirmation_kb = types.InlineKeyboardMarkup(inline_keyboard=[
    [types.InlineKeyboardButton(text='Отправить заявку✔', callback_data='confirm')],
    [types.InlineKeyboardButton(text='Отменить заявку❌', callback_data='deny')]
])

delete_kb = types.InlineKeyboardMarkup(inline_keyboard=[
    [types.InlineKeyboardButton(text='Удалить запись❌', callback_data='delete')]
])

admin_kb = types.ReplyKeyboardMarkup(resize_keyboard=True, keyboard=[
    [types.KeyboardButton(text='Broadcast📢')],
    [types.KeyboardButton(text='Показать все записи📋')]
])