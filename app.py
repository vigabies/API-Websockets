from flask import Flask, app, jsonify, request
from repository.database import db
from db_models.payment import Payment
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///payments.db'
app.config['SECRET_KEY'] = 'your_secret_key'

db.init_app(app)

@app.route('/payments/pix', methods=['POST'])
def create_pix_payment():
    data = request.get_json()
    #validações
    if 'value' not in data:
        return jsonify({"message": "Invalid value"}), 400

    expiration_date = datetime.now() + timedelta(minutes=30) 

    new_payment = Payment(
        value=data['value'],
        expiration_date=expiration_date
    )

    db.session.add(new_payment)
    db.session.commit()

    return jsonify({"message": "PIX payment created successfully",
                    "payment_id": new_payment.to_dict()})

@app.route('/payments/pix/confirmation', methods=['POST'])
def confirm_pix_payment():
    return jsonify({"message": "PIX payment confirmed successfully"})

@app.route('/payments/pix/<int:payment_id>', methods=['GET'])
def payment_pix_id(payment_id):
    return 'Payment PIX'

if __name__ == '__main__':
    app.run(debug=True)