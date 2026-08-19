import aiomysql

class Database:
    host = "127.0.0.1"
    port = 3306
    user = "root"
    password = "diyorbek"
    database = "oyintopbot"

    @classmethod
    async def create_table(cls):
        conn = await aiomysql.connect(
            host=cls.host,
            port=cls.port,
            user=cls.user,
            password=cls.password,
            autocommit=True
        )
        try:
            async with conn.cursor() as cursor:
                await cursor.execute(f"CREATE DATABASE IF NOT EXISTS {cls.database}")
                await cursor.execute(f"USE {cls.database}")
                
                table_exists = False
                col_names = []
                try:
                    await cursor.execute("SHOW COLUMNS FROM game")
                    columns = await cursor.fetchall()
                    for col in columns:
                        name = col[0]
                        if isinstance(name, bytes):
                            name = name.decode('utf-8')
                        col_names.append(name.lower())
                    table_exists = True
                except Exception:
                    pass

               
                if table_exists and 'nomi' not in col_names:
                    await cursor.execute("DROP TABLE game")
                
                await cursor.execute("""
                    CREATE TABLE IF NOT EXISTS game (
                        id INT PRIMARY KEY AUTO_INCREMENT,
                        nomi VARCHAR(100),
                        turi VARCHAR(50),
                        reyting INT,
                        hajmi INT,
                        yangilanish DATE,
                        download_adress VARCHAR(255)
                    )
                """)
            
                await cursor.execute("SELECT COUNT(*) FROM game")
                count = await cursor.fetchone()
                if count and count[0] == 0:
                    import datetime
                    today = datetime.date.today().strftime("%Y-%m-%d")
                    await cursor.execute("""
                        INSERT INTO game (nomi, turi, reyting, hajmi, yangilanish, download_adress) VALUES
                        ('Minecraft', 'Sarguzasht', 5, 200, %s, 'https://minecraft.net'),
                        ('PUBG Mobile', 'Ekshen', 5, 1500, %s, 'https://pubgmobile.com'),
                        ('Free Fire', 'Ekshen', 4, 800, %s, 'https://ff.garena.com')
                    """, (today, today, today))
                else:
                    await cursor.execute("UPDATE game SET nomi = 'PUBG Mobile', download_adress = 'https://pubgmobile.com' WHERE nomi = 'GTA 5'")
                    await cursor.execute("UPDATE game SET nomi = 'Free Fire', download_adress = 'https://ff.garena.com' WHERE nomi = 'FIFA 23'")
                    await cursor.execute("UPDATE game SET nomi = 'Minecraft', download_adress = 'https://minecraft.net' WHERE nomi = 'Tetris'")
        finally:
            conn.close()

    @classmethod
    async def connect(cls):
        conn = await aiomysql.connect(
            host=cls.host,
            port=cls.port,
            user=cls.user,
            password=cls.password,
            db=cls.database,
            autocommit=True
        )
        print("Bazaga ulandi!!")
        return conn

    @classmethod
    async def game_list(cls):
        conn = await cls.connect()
        try:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute("SELECT * FROM game")
                results = await cursor.fetchall()
            return results
        finally:
            conn.close()

    @classmethod
    async def add_game(cls, nomi: str, turi: str, reyting: int, hajmi: int, yangilanish: str, download_adress: str):
        conn = await cls.connect()
        try:
            async with conn.cursor() as cursor:
                await cursor.execute(
                    "INSERT INTO game (nomi, turi, reyting, hajmi, yangilanish, download_adress) VALUES (%s, %s, %s, %s, %s, %s)",
                    (nomi, turi, reyting, hajmi, yangilanish, download_adress)
                )
            return True
        finally:
            conn.close()

    @classmethod
    async def search_games(cls, query: str):
        conn = await cls.connect()
        try:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute(
                    "SELECT * FROM game WHERE nomi LIKE %s OR turi LIKE %s",
                    (f"%{query}%", f"%{query}%")
                )
                results = await cursor.fetchall()
            return results
        finally:
            conn.close()

    @classmethod
    async def delete_game(cls, game_id):
        conn = await cls.connect()
        try:
            async with conn.cursor() as cursor:
                await cursor.execute("DELETE FROM game WHERE id = %s", (game_id,))
        finally:
            conn.close()
