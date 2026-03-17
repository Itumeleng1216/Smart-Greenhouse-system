import pymysql

DB_HOST = "localhost"
DB_USER = "root"
DB_PASSWORD = ""
DB_NAME =  "one_more_dance_db"

def get_connection():
    connection = pymysql.connect(
        host=DB_HOST,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor
    )

    return connection
    
def get_user(username: str):
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * from users WHERE username = %s", (username))
            user = cursor.fetchone()
            if user:
                return user
            else:
                return None
    except Exception as E:
        print(E, "Error")
        raise E
    finally:
        conn.close()

def get_user_sensor_data(user_id: int):
    if not user_id:
        return None

    try:
        conn = get_connection()
        with conn.cursor() as cursor:
            cursor.execute("""
                SELECT s.*
                FROM sensor_data s
                JOIN `groups` g ON s.group_id = g.id
                JOIN user_groups ug ON g.id = ug.group_id
                JOIN (
                    SELECT group_id, MAX(created_at) AS latest_time
                    FROM sensor_data
                    GROUP BY group_id
                ) latest ON latest.group_id = s.group_id AND latest.latest_time = s.created_at
                WHERE ug.user_id = %s
            """, (user_id,))

            sensors = cursor.fetchall() 
        return {"sensors": [{"id": row.get('id'), "value": row.get('value'), "name": row.get('name'), "create_at": row.get("created_at")} for row in sensors]}

    except Exception as e:
        print("error", e)
        return None

    finally:
        conn.close()