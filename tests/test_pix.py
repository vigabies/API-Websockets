import sys
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.append(ROOT)

import pytest
from payments.pix import Pix


def test_create_pix_payment():
    pix_instance = Pix()

    payment_info = pix_instance.create_pix_payment(base_dir=ROOT)

    print(payment_info)

    assert "bank_payment_id" in payment_info
    assert "qr_code_path" in payment_info

    qr_code_path = payment_info['qr_code_path']
    assert os.path.isfile(f"{ROOT}/static/img/{payment_info['qr_code_path']}.png")