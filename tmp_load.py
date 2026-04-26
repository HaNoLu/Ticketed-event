import pymysql
import os


conn = pymysql.connect(host='localhost', user='root', password='Admin@123')
cursor = conn.cursor()
cursor.execute('CREATE DATABASE IF NOT EXISTS event2')
conn.close()






