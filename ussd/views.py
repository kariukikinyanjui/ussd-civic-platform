import json
import logging
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.conf import settings
from django.core.cache import cache
from .menu_logic import USSDMenu

# Set up logging
logger = logging.getLogger(__name__)

@csrf_exempt
@require_http_methods(["GET", "POST"])
def ussd_handler(request):
    # Log the incoming request
    logger.info(f"Request method: {request.method}")
    logger.info(f"Request headers: {dict(request.headers)}")
    
    if request.method == 'GET':
        logger.info("GET request received - returning readiness message")
        return HttpResponse("USSD endpoint is ready", status=200)
    
    # Handle POST request
    try:
        # Parse the request body
        body = request.body.decode('utf-8')
        logger.info(f"Raw request body: {body}")
        
        # Try to parse as JSON first
        try:
            data = json.loads(body)
        except json.JSONDecodeError:
            # Fall back to form data
            data = request.POST.dict()
            logger.info(f"Form data: {data}")
        
        session_id = data.get('sessionId', 'default_session')
        phone_number = data.get('phoneNumber', '+254000000000')
        text = data.get('text', '').strip()
        
        logger.info(f"Session ID: {session_id}, Phone: {phone_number}, Text: '{text}'")
        
        # Check if we have a session
        session_data = cache.get(session_id, {})
        logger.info(f"Session data from cache: {session_data}")
        
        # Initialize menu handler
        menu = USSDMenu(session_id, phone_number)
        
        # Process input
        response = menu.handle_input(text)
        
        # Save session
        menu.save_session()
        logger.info(f"Session data saved: {menu.session_data}")
        
        logger.info(f"Response: {response}")
        return HttpResponse(response, content_type='text/plain')
    
    except Exception as e:
        logger.error(f"Error processing USSD request: {e}", exc_info=True)
        return HttpResponse("END Sorry, an error occurred. Please try again later.", content_type='text/plain')
