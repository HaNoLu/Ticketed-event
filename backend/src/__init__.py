from flask import Flask
from flask_sqlalchemy import SQLAlchemy
app=Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:Admin%40123@localhost/dbticket'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db=SQLAlchemy(app)

if __name__ == '__main__':
    with app.app_context():
        #db.drop_all()
        #db.create_all()
        print("--- Đã reset xong Database ticket! ---")
    app.run(debug=True, port=8000)