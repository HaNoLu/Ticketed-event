from flask import Flask
from flask_sqlalchemy import SQLAlchemy
app=Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:08032005@localhost/event'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db=SQLAlchemy(app)

if __name__ == '__main__':
    with app.app_context():
        # Lệnh này sẽ xóa sạch các bảng cũ
        db.drop_all()
        # Lệnh này tạo lại các bảng dựa trên Model bạn đã khai báo
        db.create_all()
        print("--- Đã reset xong Database ticket! ---")

    app.run(debug=True, port=8000)