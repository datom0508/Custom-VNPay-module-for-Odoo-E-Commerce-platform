import logging
import hashlib
import hmac
import urllib.parse
from odoo import http
from odoo.http import request

# _logger = logging.getLogger(__name__)

class VNPayController(http.Controller):

    @http.route('/payment/vnpay/return', type='http', auth='public', methods=['GET', 'POST'], csrf=False)
    def vnpay_return(self, **kwargs):
        """Hứng, xác thực và xử lý dữ liệu trả về từ VNPay."""
        # _logger.info("Nhận dữ liệu Return từ VNPay: %s", kwargs)

        if not kwargs:
            return request.redirect('/payment/status')

        try:
            # tìm giao dịch bằng ORM của Odoo
            txn_ref = kwargs.get('vnp_TxnRef')
            tx_sudo = request.env['payment.transaction'].sudo().search([
                ('reference', '=', txn_ref),
                ('provider_code', '=', 'vnpay')
            ], limit=1)

            if not tx_sudo:
                # _logger.error("Không tìm thấy giao dịch với mã tham chiếu: %s", txn_ref)
                return request.redirect('/payment/status')

            # Tách chữ ký của VNPay trả về để tự tính toán lại
            vnp_SecureHash = kwargs.pop('vnp_SecureHash', '')
            kwargs.pop('vnp_SecureHashType', None) # Bỏ qua key này nếu có

            # Lọc các tham số có tiền tố vnp_ và sắp xếp theo bảng chữ cái
            input_data = {k: v for k, v in kwargs.items() if k.startswith('vnp_') and v}
            sorted_keys = sorted(input_data.keys())
            
            hash_data = []
            for key in sorted_keys:
                val = urllib.parse.quote_plus(str(input_data[key]))
                hash_data.append(f"{key}={val}")
            
            sign_data = '&'.join(hash_data)

            # Lấy Secret Key từ cấu hình payment_provider.py và băm chuỗi
            secret_key = tx_sudo.provider_id.vnpay_hash_secret
            my_checksum = hmac.new(
                secret_key.encode('utf-8'), 
                sign_data.encode('utf-8'), 
                hashlib.sha512
            ).hexdigest()

            # So sánh
            if my_checksum == vnp_SecureHash:
                response_code = kwargs.get('vnp_ResponseCode')
                if response_code == '00':
                    # nếu thành công thì hoàn tất quotatiuon
                    tx_sudo._set_done() 
                else:
                    tx_sudo._set_canceled(f"VNPay: Thanh toán thất bại (Mã lỗi: {response_code})")
            else:
                # _logger.error("VNPay: Sai chữ ký bảo mật!")
                tx_sudo._set_error("Lỗi xác thực chữ ký bảo mật từ VNPay.")

        except Exception as e:
            logging.error("Lỗi xử lý logic VNPay Return: %s", str(e))

        # luôn điều hướng về trang trạng thái để xem kết quả
        return request.redirect('/payment/status')