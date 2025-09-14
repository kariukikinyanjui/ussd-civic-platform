from django.core.cache import cache
from .models import USSDUser, Report, FactCheckRequest
import logging


logger = logging.getLogger(__name__)

class USSDMenu:
    def __init__(self, session_id, phone_number):
        self.session_id = session_id
        self.phone_number = phone_number
        self.session_data = cache.get(session_id, {})

        logger.info(f"Loaded session data: {self.session_data}")

        if not self.session_data:
            self.session_data = {
                'current_menu': 'main',
                'user_input': [],
                'data': {}  # Store temporary data
            }
            logger.info("Created new session data")
    
    def save_session(self):
        cache.set(self.session_id, self.session_data, timeout=300)
        logger.info(f"Saved session: {self.session_data}")
    
    def handle_input(self, input_text):
        """Main state machine logic for menu navigation"""
        if input_text:
            # For USSD, input comes as "1*2*3" for multiple selections
            # We need to split and process each part
            parts = input_text.split('*')
            for part in parts:
                if part: # Skip empty parts
                    self.session_data['user_input'].append(part)
                    logger.info(f"Added input: {part}, Current inputs: {self.session_data['user_input']}")
        
        current_menu = self.session_data['current_menu']
        logger.info(f"Current menu: {current_menu}")
        
        if current_menu == 'main':
            return self.main_menu()
        elif current_menu == 'menu_option':
            return self.process_menu_option()
        elif current_menu == 'report_type':
            return self.report_type_menu()
        elif current_menu == 'report_subtype':
            return self.process_report_subtype()
        elif current_menu == 'report_details':
            return self.report_details()
        elif current_menu == 'fact_check':
            return self.fact_check_menu()
        elif current_menu == 'fact_check_input':
            return self.process_fact_check()
        elif current_menu == 'language_select':
            return self.language_select()
        elif current_menu == 'language_option':
            return self.process_language_option()
        elif current_menu == 'emergency_help':
            return self.emergency_help()
        else:
            return self.main_menu()

    def main_menu(self):
        menu_text = "CON CivicEngage Kenya\n"
        menu_text += "1. Report Misinformation\n"
        menu_text += "2. Report Hate Speech\n"
        menu_text += "3. Fact Check Request\n"
        menu_text += "4. Change Language\n"
        menu_text += "5. Emergency Help"
        
        self.session_data['current_menu'] = 'menu_option'
        self.save_session()
        return menu_text

    def process_menu_option(self):
        if not self.session_data['user_input']:
            return self.main_menu()
            
        option = self.session_data['user_input'][-1]
        logger.info(f"Processing menu option: {option}")
        
        if option == '1':
            self.session_data['current_menu'] = 'report_type'
            self.session_data['report_category'] = 'misinformation'
            return self.report_type_menu()
        elif option == '2':
            self.session_data['current_menu'] = 'report_type'
            self.session_data['report_category'] = 'hate_speech'
            return self.report_type_menu()
        elif option == '3':
            self.session_data['current_menu'] = 'fact_check'
            return self.fact_check_menu()
        elif option == '4':
            self.session_data['current_menu'] = 'language_select'
            return self.language_select()
        elif option == '5':
            self.session_data['current_menu'] = 'emergency_help'
            return self.emergency_help()
        else:
            return "END Invalid option. Please try again."

    def report_type_menu(self):
        menu_text = "CON Please select type:\n"
        menu_text += "1. False voting information\n"
        menu_text += "2. Fake candidate statements\n"
        menu_text += "3. Incitement to violence\n"
        menu_text += "4. Other misinformation"
        
        self.session_data['current_menu'] = 'report_subtype'
        self.save_session()
        return menu_text

    def process_report_subtype(self):
        if not self.session_data['user_input']:
            return self.report_type_menu()
            
        option = self.session_data['user_input'][-1]
        subtypes = {
            '1': 'False voting information',
            '2': 'Fake candidate statements',
            '3': 'Incitement to violence',
            '4': 'Other misinformation'
        }
        
        if option in subtypes:
            self.session_data['report_subtype'] = subtypes[option]
            self.session_data['current_menu'] = 'report_details'
            self.save_session()
            return "CON Please describe the incident in detail:"
        else:
            return "END Invalid option. Please try again."

    def report_details(self):
        if not self.session_data['user_input']:
            return "END Invalid input. Please start again."
            
        description = self.session_data['user_input'][-1]
        
        # Save report to database
        user, created = USSDUser.objects.get_or_create(
            phone_number=self.phone_number
        )
        
        Report.objects.create(
            user=user,
            category=self.session_data.get('report_category', 'misinformation'),
            description=description,
            location='Kenya',  # Could be enhanced with location data
            severity=3  # Default medium severity
        )
        
        # Clear session
        cache.delete(self.session_id)
        
        return "END Thank you for your report. It has been recorded and will be investigated."

    def fact_check_menu(self):
        self.session_data['current_menu'] = 'fact_check_input'
        self.save_session()
        return "CON Please enter the claim you want to fact-check:"

    def process_fact_check(self):
        if not self.session_data['user_input']:
            return self.fact_check_menu()
            
        claim = self.session_data['user_input'][-1]
        
        # Save fact check request to database
        user, created = USSDUser.objects.get_or_create(
            phone_number=self.phone_number
        )
        
        FactCheckRequest.objects.create(
            user=user,
            claim=claim
        )
        
        # Clear session
        cache.delete(self.session_id)
        
        return "END Thank you. Your fact-check request has been submitted. We'll respond via SMS."

    def language_select(self):
        menu_text = "CON Select language:\n"
        menu_text += "1. English\n"
        menu_text += "2. Kiswahili\n"
        menu_text += "3. Kikuyu\n"
        menu_text += "4. Dholuo"
        
        self.session_data['current_menu'] = 'language_option'
        self.save_session()
        return menu_text

    def process_language_option(self):
        if not self.session_data['user_input']:
            return self.language_select()
            
        option = self.session_data['user_input'][-1]
        languages = {
            '1': 'en',
            '2': 'sw',
            '3': 'ki',
            '4': 'lu'
        }
        
        if option in languages:
            user, created = USSDUser.objects.get_or_create(
                phone_number=self.phone_number
            )
            user.language = languages[option]
            user.save()
            
            cache.delete(self.session_id)
            return "END Language preference updated successfully."
        else:
            return "END Invalid option. Please try again."

    def emergency_help(self):
        # Save emergency report
        user, created = USSDUser.objects.get_or_create(
            phone_number=self.phone_number
        )
        
        Report.objects.create(
            user=user,
            category='emergency',
            description='Emergency assistance requested',
            location='Kenya',
            severity=5  # Highest severity
        )
        
        cache.delete(self.session_id)
        return "END Emergency assistance has been requested. Help will be contacted immediately."
