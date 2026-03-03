import mysql.connector

def get_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="MaThViKa@2006",   # change if needed
        database="users_db"
    )