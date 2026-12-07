from flask import Flask, app, jsonify, request

app = Flask(__name__)

@app.route('/payments/pix', methods=['POST'])
def create_pix_payment():
    return jsonify({"message": "PIX payment created successfully"})

@app.route('/payments/pix/confirmation', methods=['POST'])
def confirm_pix_payment():
    return jsonify({"message": "PIX payment confirmed successfully"})

@app.route('/payments/pix/<int:payment_id>', methods=['GET'])
def payment_pix_id(payment_id):
    return 'Payment PIX'

if __name__ == '__main__':
    app.run(debug=True)