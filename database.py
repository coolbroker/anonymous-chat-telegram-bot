import asyncpg
import config
import json

from project_types import User

class Database:
    _instance = None

    def __init__(self, pool):
        self.pool = pool

    @classmethod
    async def init(cls, pool):
        db = cls(pool)
        cls._instance = db

        await db.create_db_if_not_exists()

    async def create_db_if_not_exists(self):
        async with self.pool.acquire() as conn:
            await conn.execute("""CREATE TABLE IF NOT EXISTS users (
                                    user_id BIGINT,
                                    state TEXT DEFAULT 'menu',
                                    current_conversational_id BIGINT
                                    );""")

    async def create_user_if_not_exists(self, user_id: int):
        async with self.pool.acquire() as conn:
            user = await conn.fetchrow("""SELECT * FROM users WHERE user_id = $1""", user_id)

            if user is None:
                await conn.execute("""INSERT INTO users (user_id) VALUES ($1);""", user_id)

    async def get_user_data(self, user_id):
        async with self.pool.acquire() as conn:
            user = await conn.fetchrow("""SELECT * FROM users WHERE user_id = $1""", user_id)
            return User(user['user_id'], user['state'], user['current_conversational_id'])

    async def change_state(self, user_id, new_state: str):
        async with self.pool.acquire() as conn:
            await conn.execute("""UPDATE users SET state = $1 WHERE user_id = $2""", new_state, user_id)

    async def get_searching_users(self):
        async with self.pool.acquire() as conn:
            users = await conn.fetch("""SELECT * FROM users WHERE state = 'search';""")

            result = []

            for user in users:
                result.append(User(user['user_id'], user['state'], user['current_conversational_id']))

            return result

    async def set_conversation(self, first_user_id: int, second_user_id: int):
        async with self.pool.acquire() as conn:
            await conn.execute("UPDATE users SET current_conversational_id = $1 WHERE user_id = $2", first_user_id, second_user_id)
            await conn.execute("UPDATE users SET current_conversational_id = $1 WHERE user_id = $2", second_user_id, first_user_id)
            await conn.execute("UPDATE users SET state = $1 WHERE user_id = $2", "conversation", first_user_id)
            await conn.execute("UPDATE users SET state = $1 WHERE user_id = $2", "conversation", second_user_id)

    async def get_conversation_partner(self, user_id):
        userdata = await self.get_user_data(user_id)
        partner = await self.get_user_data(userdata.current_conversational_id)

        return partner

    async def end_conversation(self, first_user_id: int):
        partner = await self.get_conversation_partner(first_user_id)
        second_user_id = partner.user_id

        async with self.pool.acquire() as conn:
            await conn.execute("UPDATE users SET current_conversational_id = $1 WHERE user_id = $2", 0, second_user_id)
            await conn.execute("UPDATE users SET current_conversational_id = $1 WHERE user_id = $2", 0, first_user_id)
            await conn.execute("UPDATE users SET state = $1 WHERE user_id = $2", "menu", first_user_id)
            await conn.execute("UPDATE users SET state = $1 WHERE user_id = $2", "menu", second_user_id)

    @classmethod
    def get_instance(cls):
        return cls._instance