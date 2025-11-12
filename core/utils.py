"""Utility functions for CampusCraft."""
import qrcode
from io import BytesIO
from django.core.files.base import ContentFile
from django.conf import settings


def generate_upi_qr_code(upi_id, amount, transaction_id=None):
    """
    Generate a Google Pay/UPI QR code for payment.
    
    Args:
        upi_id: UPI ID of the recipient (e.g., username@paytm)
        amount: Amount to be paid
        transaction_id: Optional transaction ID for reference
    
    Returns:
        BytesIO object containing the QR code image
    """
    # UPI payment URL format: upi://pay?pa=<UPI_ID>&am=<AMOUNT>&tn=<TRANSACTION_NOTE>&cu=INR
    upi_url = f"upi://pay?pa={upi_id}&am={amount:.2f}&tn=CampusCraft Payment"
    if transaction_id:
        upi_url += f" - Txn ID: {transaction_id}"
    upi_url += "&cu=INR"
    
    # Create QR code
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(upi_url)
    qr.make(fit=True)
    
    # Create image
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to BytesIO
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    
    return buffer

