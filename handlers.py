from aiogram import Router, F, types, Bot
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext 
from aiogram.fsm.state import StatesGroup, State
from aiogram.filters.callback_data import CallbackData 
from database import Database
from database import db
from keyboard import kb, confirmation_kb, admin_kb
from config import ADMIN

router = Router()


class Appointment(StatesGroup):
    full_name = State()
    phone = State()
    car_brand = State()
    car_number = State()
    date_time = State()

class Broadcast(StatesGroup):
    mes = State()

@router.message(CommandStart())
async def cmd_start(message: Message):
    await db.add_user(user_id=message.chat.id)
    await message.answer("Привет! В этом боте ты можешь записаться на шиномонтаж", reply_markup=kb)
   
@router.message(F.text == '/admin')
async def cmd_register(message: Message):
    for admin_id in ADMIN:
        await message.answer('Включён режим админа', reply_markup=admin_kb)

@router.message(F.text == 'Broadcast📢')
async def cmd_register(message: Message, state: FSMContext):
    await message.answer('Введите сообщение, которое нужно разослать')
    await state.set_state(Broadcast.mes)

@router.message(Broadcast.mes)
async def cmd_broadcast(message: Message, state: FSMContext, bot: Bot):
   
    users = await db.get_users()
    for user in users:
        try:
            await bot.send_message(user['user_id'], message.text)
        except Exception as e:
            print(f"Не удалось разослать пользователю {user['user_id']}: {e}")
    await state.clear()
    await message.answer('Сообщение разослано')
        

@router.message(F.text == 'Показать все записи📋')
async def cmd_show_appointments(message: Message):
    data = await db.get_all_appointments()
    if not data:
        await message.answer('Нет записей на шиномонтаж.')
        return
    for record in data:
        report = (
            f"Данные записи:\n"
            f"ФИО: {record['full_name']}\n"
            f"Номер телефона: {record['phone']}\n"
            f"Название машины: {record['car_brand']}\n"
            f"Госномер: {record['car_number']}\n"
            f"Время: {record['appointment_date_time']}"
        )
        await message.answer(report, reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Удалить запись❌', callback_data=f'delete_{record["id"]}')]
        ]))

@router.callback_query(F.data.startswith('delete_'))
async def delete_appointment(callback: CallbackQuery):
    record_id = int(callback.data.split('_')[1])
    result = await db.delete_appointment_by_id(appointment_id=record_id)
    if result == 'DELETE 1':
        await callback.answer('Запись удалена')
        await callback.message.delete()
    else:
        await callback.answer('Ошибка при удалении записи')

@router.message(F.text == 'Удалить запись❌')
async def cmd_delete(message: Message):
    data = await db.get_appointments(user_id=message.chat.id)
    if not data:
        await message.answer('У вас нет записей на шиномонтаж.')
        return
    for record in data:
        report = (
            f"Ваши данные:\n"
            f"ФИО: {record['full_name']}\n"
            f"Номер телефона: {record['phone']}\n"
            f"Название машины: {record['car_brand']}\n"
            f"Госномер: {record['car_number']}\n"
            f"Время: {record['appointment_date_time']}"
        )
        await message.answer(report, reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Удалить запись❌', callback_data=f'delete_{record["user_id"]}')]
        ]))

@router.callback_query(F.data.startswith('delete_'))
async def delete_appointment(callback: CallbackQuery):
    record_id = int(callback.data.split('_')[1])
    await db.delete_appointment(user_id=record_id)
    await callback.answer('Запись удалена')
    await callback.message.delete()
    

@router.message(F.text == 'Записаться на шиномонтаж🛠')
async def cmd_register(message: Message, state: FSMContext):
    await message.answer('Введите ваше ФИО:')
    await state.set_state(Appointment.full_name)

@router.message(Appointment.full_name)
async def process_full_name(message: Message, state: FSMContext):
    if len(message.text.split()) < 2:
        await message.answer('Пожалуйста, введите полное ФИО (хотя бы имя и фамилию).')
        return
    
    await state.update_data(full_name=message.text)
    await message.answer('Введите номер телефона:\nПример: +79991234567')
    await state.set_state(Appointment.phone)

@router.message(Appointment.phone)
async def process_phone(message: Message, state: FSMContext):
    if not message.text.startswith('+') or not message.text[1:].isdigit() or len(message.text) < 10:
        await message.answer('Пожалуйста, введите корректный номер телефона в формате +79991234567.')
        return
    await state.update_data(phone=message.text)
    await message.answer('Введите номер машины:')
    await state.set_state(Appointment.car_number)

@router.message(Appointment.car_number)
async def process_car_number(message: Message, state: FSMContext):
    if len(message.text) < 5:
        await message.answer('Пожалуйста, введите корректный номер машины (не менее 5 символов).')
        return
    await state.update_data(car_number=message.text)
    await message.answer('Введите название машины:')
    await state.set_state(Appointment.car_brand)
    
@router.message(Appointment.car_brand)
async def process_car_brand(message: Message, state: FSMContext):
    await state.update_data(car_brand=message.text)
    await message.answer('Введите дату и время:')
    await state.set_state(Appointment.date_time)

@router.message(Appointment.date_time)
async def process_date_time(message: Message, state: FSMContext):
    if len(message.text) < 5:
        await message.answer('Пожалуйста, введите корректную дату и время (не менее 5 символов).')
        return
    await state.update_data(date_time=message.text)
    data = await state.get_data()
    
    report = (
        f"Пожалуйста, сверьте Ваши данные:\n"
        f"ФИО: {data['full_name']}\n"
        f"Номер телефона: {data['phone']}\n"
        f"Название машины: {data['car_brand']}\n"
        f"Госномер: {data['car_number']}\n"
        f"Время: {data['date_time']}"
    )
    
    await message.answer(report, reply_markup=confirmation_kb)


@router.callback_query(F.data == 'confirm')
async def send_to_admin(callback: CallbackQuery, state: FSMContext, bot: Bot):
    data = await state.get_data()
    
    try:
        
        await db.add_appointment(
            user_id=callback.from_user.id,
            full_name=data['full_name'],
            phone=data['phone'],
            car_brand=data['car_brand'],
            car_number=data['car_number'],
            date_time=data['date_time']
        )
    except Exception as e:
        print(f"Ошибка записи в базу: {e}")
        return await callback.answer("Ошибка при сохранении в базу данных.")

    admin_message = (
        f"🆕 Новая запись на шиномонтаж!\n\n"
        f"👤 Клиент: {data['full_name']}\n"
        f"📞 Тел: {data['phone']}\n"
        f"🚗 Авто: {data['car_brand']} ({data['car_number']})\n"
        f"⏰ Время: {data['date_time']}"
    )
    for admin_id in ADMIN:
        await bot.send_message(admin_id, admin_message)

    await callback.message.edit_text("✅ Вы записаны! Ожидайте звонка.")
    await state.clear()
    await callback.answer()

@router.callback_query(F.data == 'deny')
async def send_to_admin(callback: CallbackQuery, state: FSMContext, bot: Bot):
    await callback.message.edit_text("❎Вы отклонили заявку.")
    await state.clear()
    await callback.answer()