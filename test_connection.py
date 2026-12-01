
from sqlalchemy import text
from database import engine

print("Starting database connection test...")

try:
    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT DATABASE()")
        )

        database_name = result.scalar()

        print("MySQL Connected Successfully!")
        print("Database Name:", database_name)

except Exception as error:
    print("Database Connection Failed!")
    print(error)

print("Test completed.")
