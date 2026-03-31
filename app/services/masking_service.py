import re

def mask_pii(text):
    if not text:
        return text
    
    # Mask Email
    # Look for anything resembling an email
    email_pattern = r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+'
    text = re.sub(email_pattern, '[EMAIL_HIDDEN]', text)
    
    # Mask Phone Numbers
    # Matches various formats: +1-800-555-0199, (800) 555-0199, 800.555.0199, 800-555-0199, etc.
    phone_pattern = r'(?:\+?(\d{1,3}))?[-. (]*(\d{3})[-. )]*(\d{3})[-. ]*(\d{4})(?: *x(\d+))?'
    text = re.sub(phone_pattern, '[PHONE_HIDDEN]', text)
    
    return text
