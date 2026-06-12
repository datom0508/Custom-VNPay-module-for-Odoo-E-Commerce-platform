from odoo import models, fields, api
from datetime import datetime
import urllib.parse
import hashlib
import hmac

# thông tin của 1 giao dịch vnpay
class PaymentTransaction(models.Model):
    _inherit = 'payment.transaction'

    def _get_specific_rendering_values(self, processing_values):
        """chuẩn bị thông tin thanh toán gửi đến checkout form."""
        res = super()._get_specific_rendering_values(processing_values)
        if self.provider_code != 'vnpay':
            return res
        
        provider = self.provider_id
        base_url = self.provider_id.get_base_url()

        # các thông số của vnpay
        vnp_params = {
            'vnp_Version': '2.1.0',
            'vnp_Command': 'pay',
            'vnp_TmnCode': provider.vnpay_tmn_code, # lấy từ model provider
            'vnp_Locale': 'vn',
            'vnp_CurrCode': self.currency_id.name,
            'vnp_TxnRef': self.reference,
            'vnp_OrderInfo': f'Thanh toán đơn hàng {self.reference}',
            'vnp_OrderType': 'other',
            'vnp_Amount': int(self.amount * 100),
            'vnp_ReturnUrl': f'{base_url}/payment/vnpay/return',
            'vnp_IpAddr': '127.0.0.1',
            'vnp_CreateDate': datetime.now().strftime('%Y%m%d%H%M%S')
        }
        
        # sắp xếp các key theo bảng chữ cái để chuẩn bị băm
        sorted_keys = sorted(vnp_params.keys())
        hash_data = []
        for key in sorted_keys:
            val = urllib.parse.quote_plus(str(vnp_params[key]))
            hash_data.append(f"{key}={val}")
        
        sign_data = '&'.join(hash_data)

        # băm dữ liệu bằng HMAC-SHA512
        secret_key = provider.vnpay_hash_secret
        vnp_SecureHash = hmac.new(
            secret_key.encode('utf-8'), 
            sign_data.encode('utf-8'), 
            hashlib.sha512
        ).hexdigest()

        # gắn kết quả hash vào payload
        vnp_params['vnp_SecureHash'] = vnp_SecureHash

        # trả về url gốc và toàn bộ dictionary tham số
        return {
            'api_url': provider.vnpay_payment_url,
            'vnp_params': vnp_params,
        }
    