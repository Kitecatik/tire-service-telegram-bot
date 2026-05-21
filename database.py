import asyncpg
import logging
from config import DB_USER, DB_PASS, DB_HOST, DB_NAME

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.pool = None

    async def connect(self):
        try:
            self.pool = await asyncpg.create_pool(
                user=DB_USER,
                password=DB_PASS,
                database=DB_NAME,
                host=DB_HOST
            )
            logger.info("✅ Успешно подключено к базе данных")
        except Exception as e:
            logger.error(f"❌ Ошибка подключения к БД: {e}")
            raise
        
    async def add_appointment(self, user_id, full_name, phone, car_brand, car_number, date_time):
        async with self.pool.acquire() as conn:
            await conn.execute(
            """
            INSERT INTO appointments (user_id, full_name, phone, car_brand, car_number, appointment_date_time)
            VALUES ($1, $2, $3, $4, $5, $6)
            """,
            user_id, full_name, phone, car_brand, car_number, date_time
        )
            
    
    async def add_user(self, user_id):
        async with self.pool.acquire() as conn:
            await conn.execute('INSERT INTO users (user_id) VALUES ($1) ON CONFLICT (user_id) DO NOTHING', user_id)
            
    async def get_users(self):
        async with self.pool.acquire() as conn:
            return await conn.fetch('SELECT user_id FROM users')
        
    async def delete_appointment(self, user_id):
        async with self.pool.acquire() as conn:
            await conn.execute('DELETE FROM appointments WHERE user_id = $1', user_id)
    
    async def get_appointments(self, user_id):
        async with self.pool.acquire() as conn:
            return await conn.fetch('SELECT * FROM appointments WHERE user_id = $1', user_id)
    
    async def get_all_appointments(self):
        async with self.pool.acquire() as conn:
            return await conn.fetch('SELECT id, user_id, full_name, phone, car_brand, car_number, appointment_date_time FROM appointments ORDER BY appointment_date_time')
    
    async def delete_appointment_by_id(self, appointment_id):
        async with self.pool.acquire() as conn:
            result = await conn.execute('DELETE FROM appointments WHERE id = $1', appointment_id)
            return result
            
db = Database()