from flask import Flask, app, jsonify, render_template, request, send_file
from db_models import payment
from repository.database import db
from db_models.payment import Payment
from datetime import datetime, timedelta
from payments.pix import Pix
from flask_socketio import SocketIO

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///payments.db'
app.config['SECRET_KEY'] = 'your_secret_key'

db.init_app(app)
socketio = SocketIO(app)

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

    pix_obj = Pix()
    data_payment_pix = pix_obj.create_pix_payment()
    new_payment.bank_payment_id = data_payment_pix['bank_payment_id']
    new_payment.qr_code = data_payment_pix['qr_code_path']

    db.session.add(new_payment)
    db.session.commit()

    return jsonify({"message": "PIX payment created successfully",
                    "payment_id": new_payment.to_dict()})

@app.route('/payments/pix/qr_code/<file_name>', methods=['GET'])
def get_qr_code(file_name):
    return send_file(f'static/img/{file_name}.png', mimetype='image/png')

@app.route('/payments/pix/confirmation', methods=['POST'])
def confirm_pix_payment():
    data = request.get_json()
   
    # validações
    if 'bank_payment_id' not in data and 'value' not in data:
        return jsonify({"message": "Invalid bank_payment_id or value"}), 400
    
    # qual pagamento foi confirmado, para atualizar o status do pagamento
    payment = Payment.query.filter_by(bank_payment_id=data['bank_payment_id']).first()

    if not payment:
        return jsonify({"message": "Payment not found"}), 404

    if data.get("value") != payment.value:
        return jsonify({"message": "Invalid value"}), 400

    payment.paid = True
    db.session.commit()
    socketio.emit(f'payment_confirmed_{payment.id}', {'message': 'Payment confirmed'})
    
    return jsonify({"message": "PIX payment confirmed successfully"})

@app.route('/payments/pix/<int:payment_id>', methods=['GET'])
def payment_pix_page(payment_id):
    payment = Payment.query.get(payment_id)

    if not payment:
        return render_template('404.html')

    if payment.paid:
        return render_template('confirmed_payment.html',
                               payment_id=payment.id,
                               value=payment.value)
                            
    return render_template('payment.html',
                           payment_id=payment.id,
                           value=payment.value,
                           host="http://127.0.0.1:5000",
                           qr_code=payment.qr_code)
# websocket
@socketio.on('connect')
def handle_connect():
    print('Client connected')

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    socketio.run(app, debug=True)