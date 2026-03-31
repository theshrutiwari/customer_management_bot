import logging

logger = logging.getLogger(__name__)

def send_email(to_email, subject, body):
    # In a real app, integrate SMTP or SendGrid/AWS SES here
    logger.info(f"MOCK EMAIL SENT to {to_email}")
    logger.info(f"Subject: {subject}")
    logger.info(f"Body: {body}")
    return True

def send_sms(to_phone, message):
    # In a real app, integrate Twilio here
    logger.info(f"MOCK SMS SENT to {to_phone}")
    logger.info(f"Message: {message}")
    return True

def notify_staff_escalation(ticket_dict):
    # In a real app, send to a Slack Webhook or email staff list
    logger.info(f"MOCK STAFF NOTIFICATION: New Escalation Ticket #{ticket_dict.get('ref_number')}")
    return True

def send_booking_confirmation(appointment_dict, customer_email, customer_phone):
    subject = f"Appointment Confirmed - Ref: {appointment_dict.get('ref_code')}"
    body = f"Your appointment is confirmed for {appointment_dict.get('slot_dt')}.\nThank you for choosing GlamStudio!"
    if customer_email:
        send_email(customer_email, subject, body)
    if customer_phone:
        send_sms(customer_phone, body)
