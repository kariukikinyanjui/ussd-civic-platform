import os
import hmac
import hashlib
import environ


def verify_at_signature(request):
    """Verify Africa's Talkng signature for security"""
    signature = request.headers.get('X-AT-Signature')
    if not signature:
        return False

    data = request.body
    secret = settings.AFRICASTALKING_API_KEY.encode('utf-8')
    hashed = hmac.new(secret, data, hashlib.sha256).hexdigest()
    return hashed == signature

def send_sms(phone_number, message):
    """Send SMS using Africa's Talking"""
    try:
        sms = SMSService(
            username=settings.AFRICASTALKING_USERNAME,
            api_key=settings.AFRICASTALKING_API_KEY
        )
        response = sms.send(message, [phone_number])
        return response
    except Exception as e:
        print(f"SMS sending failed: {e}")
        return None

def check_misinformation(text):
    """Enhanced misinformation detection"""
    text_lower = text.lower()

    # Electoral misinformation patterns
    electoral_misinfo = [
        'rigged', 'fake results', 'cheat', 'steal election',
        'not voting', 'boycott', 'invalid votes'
    ]

    # Hate speech patterns
    hate_speech = [
        'tribe', 'ethnic', 'kill', 'attack', 'remove',
        'not our people', 'enemies', 'war'
    ]

    # Check for misinformation
    misinfo_detected = any(keyword in text_lower for keyword in electoral_misinfo)
    hate_detected = any(keyword in text_lower for keyworkd in hate_speech)

    return misinfo_detected, hate_detected

def generate_visual_code(severity):
    """Generate visual indicators for different severity levels"""
    if severity == 1:
        return "🟢"  # Low severity
    elif severity == 2:
        return "🟡"  # Medium-low
    elif severity == 3:
        return "🟠"  # Medium
    elif severity == 4:
        return "🔴"  # High
    else:
        return "⚫"  # Critical
