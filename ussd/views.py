from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.conf import settings
import json
import logging
from .utils import verify_at_signature
from .menu_logic import USSDMenu



# Set up logging
logger = logging.getLogger(__name__)


@csrf_exempt
@require_http_methods(["GET", "POST"])
def ussd_handler(request):
    # Log the request method and headers
    logger.info(f"Request method: {request.method}")
    logger.info(f"Request headers: {dict(request.headers)}")


    # Handle GET requests
    if request.method == 'GET':
        logger.info("GET request received - returning readiness message")
        return HttpResponse("USSD endpoint is ready", status=200)
    
    # Handle POST request
    # Verify signature in production
    if not settings.DEBUG and not verify_at_signature(request):
        return HttpResponse('Invalid signature', status=403)

    try:
        # Log the raw body
        raw_body = request.body.decode('utf-8')
        logger.info(f"Raw request body: {raw_body}")

        # Parse the JSON data
        data = json.loads(request_body)
        logger.info(f"Parsed data: {data}")

        session_id = data.get('sessionId')
        phone_number = data.get('phoneNumber')
        text = data.get('text', '').strip()

        logger.info(f"Session: {session_id}, Phone: {phone_number}, Text: '{text}'")

        # Initialize menu handler
        menu = USSDMenu(session_id, phone_number)

        # Process input based on current menu state
        if not text: # First request
            logger.info("First request = showing main menu")
            response = menu.handle_input('')
        else:
            # Handle menu options based on current state
            current_menu = menu.session_data.get('current_menu', 'main')
            logger.info(f"Current menu state: {current_menu}")

            if current_menu == 'menu_option':
                response = menu.process_menu_option()
            elif current_menu == 'report_subtype':
                response = menu.process_report_subtype()
            elif current_menu == 'report_details':
                response = menu.report_details()
            elif current_menu == 'fact_check_input':
                response = menu.process_fact_check()
            elif current_menu == 'language_option':
                response = menu.process_language_option()
            else:
                response = menu.handle_input(text)
        
        logger.info(f"Seding response: {response}")
        return HttpResponse(response, content_type='text/plan')

    except json.JSONDecodeError as e:
        logger.error(f"JSON decode error: {e}")
        return HttpResponse("END Invalid request format", content_type='text/plain')

    except Exception as e:
        # Log the error for debugging
        print(f"Error processing USSD request: {e}")
        logger.error(f"Error processing USSD request: {e}")
        return HttpResponse("END Sorry, an error occurred. Please try again later.", content_type='text/plain')
