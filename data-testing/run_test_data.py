import pymysql
from pymysql.constants import CLIENT
import sys
import os

# Create the database first
try:
    conn = pymysql.connect(host='localhost', user='root', password='Admin@123', client_flag=CLIENT.MULTI_STATEMENTS)
    cursor = conn.cursor()
    cursor.execute('CREATE DATABASE IF NOT EXISTS event2 CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci')
    conn.commit()
    print("Database event2 verified.")
except Exception as e:
    print("Error creating DB:", e)

# Use SQLAlchemy to create tables
sys.path.insert(0, os.path.abspath('backend/src'))
from app import app
from models import db
with app.app_context():
    db.create_all()
    print("All tables created.")

# Read data.sql
with open('data.sql', 'r', encoding='utf-8') as f:
    sql_script = f.read()

# Clean up DELIMITER instructions since they only apply to CLI clients
sql_script = sql_script.replace('DELIMITER $$', '')
sql_script = sql_script.replace('DELIMITER ;', '')

# We will execute the script in blocks:
# Block 1: The standard stuff before procedure
# Block 2: CREATE PROCEDURE statement (from DROP PROCEDURE to END$$)
# Block 3: The rest (CALL)
parts = sql_script.split('$$')
if len(parts) >= 2:
    # Everything before $$
    pre_proc = parts[0]
    # The END of procedure is the start of parts[1] (with END$$ removed)
    post_proc = parts[1]
    
    try:
        cursor.execute("USE event2")
        # Ensure older data is dropped natively just in case
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
        # executing previous commands
        for cmd in pre_proc.split(';'):
            if cmd.strip():
                try:
                    cursor.execute(cmd)
                except Exception as e:
                    pass
        print("Pre-proc executed.")
        
        # Execute the full CREATE PROCEDURE logic without the $$ syntax
        # The procedure definition ends with END in the split part logic.
        # Actually it's easier to just strip the $$ from the whole thing and execute as single string if MULTI_STATEMENTS is true.
        cursor.execute(sql_script.replace('$$', ';'))
        conn.commit()
        print("Procedure generated and CALL executed.")
    except Exception as e:
        print("Error executing SQL:", e)

conn.close()
