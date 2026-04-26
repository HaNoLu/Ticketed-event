import pymysql
from pymysql.constants import CLIENT
import sys
import os


try:
    conn = pymysql.connect(host='localhost', user='root', password='Admin@123', client_flag=CLIENT.MULTI_STATEMENTS)
    cursor = conn.cursor()
    cursor.execute('CREATE DATABASE IF NOT EXISTS event2 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
    conn.commit()
    print("Database event2 verified.")
except Exception as e:
    print("Error creating DB:", e)


sys.path.insert(0, os.path.abspath('backend/src'))
from app import app
from models import db
with app.app_context():
    db.create_all()
    print("All tables created.")


with open('data.sql', 'r', encoding='utf-8') as f:
    sql_script = f.read()


sql_script = sql_script.replace('DELIMITER $$', '')
sql_script = sql_script.replace('DELIMITER ;', '')





parts = sql_script.split('$$')
if len(parts) >= 2:
    
    pre_proc = parts[0]
    
    post_proc = parts[1]
    
    try:
        cursor.execute("USE event2")
        
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
        
        for cmd in pre_proc.split(';'):
            if cmd.strip():
                try:
                    cursor.execute(cmd)
                except Exception as e:
                    pass
        print("Pre-proc executed.")
        
        
        
        
        cursor.execute(sql_script.replace('$$', ';'))
        conn.commit()
        print("Procedure generated and CALL executed.")
    except Exception as e:
        print("Error executing SQL:", e)

conn.close()
