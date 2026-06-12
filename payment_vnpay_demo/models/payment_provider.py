from odoo import models, fields

class PaymentProvider(models.Model):
    _inherit = 'payment.provider'

    # Thêm vnpay vào trường code của model cha
    code = fields.Selection(
        selection_add=[('vnpay', 'VNPay Gateway')], 
        ondelete={'vnpay': 'set default'}
    )
    
    vnpay_tmn_code = fields.Char(
        string="VNPay TmnCode", 
        default='885UJ0CX', 
        required_if_provider='vnpay'
    )
    vnpay_hash_secret = fields.Char(
        string="VNPay Hash Secret", 
        default='RI040W9U35U31SC9RJYT4BECHKXYS9VH', 
        required_if_provider='vnpay'
    )
    vnpay_payment_url = fields.Char(
        string="VNPay Payment URL", 
        default='https://sandbox.vnpayment.vn/paymentv2/vpcpay.html', 
        required_if_provider='vnpay'
    )