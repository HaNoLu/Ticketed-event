import pymysql
import os

# Create database if not exists
conn = pymysql.connect(host='localhost', user='root', password='Admin@123')
cursor = conn.cursor()
cursor.execute('CREATE DATABASE IF NOT EXISTS event2')
conn.close()

# We don't execute the script through pymysql directly because pymysql has issues with DELIMITER commands native to the mysql CLI.
# The user's system doesn't recognize 'mysql' in powershell. So I will parse out the procedure body.
# Wait, actually PyMySQL can execute multiple statements if we just read the file, strip the `DELIMITER $$` lines,
# and use a single connection with `client_flag=pymysql.constants.CLIENT.MULTI_STATEMENTS`.
# But SQLAlchemy db.create_all() works well. I'll just use SQLAlchemy to create tables, then write a simple script to trigger the inserts.
