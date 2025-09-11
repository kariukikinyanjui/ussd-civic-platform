# USSD Civic Engagement Platform
A Django-based USSD application for combating electoral misinformation and hate speech in Kenya. This platform enables citizens to report incidents, request fact-checks, and access emergency asasistance via USSD, making it accessible even in low-connectivity areas.

## Features
* **Real-time Misinformation Detection:** Keyword-based detection system
* **Accessibility:** Designed for users with low literacy or digital exposure
* **Rural Accessibility:** USSD technology works on all mobile phones
* **Security:** Africa's Talking signature verification for all requests
* **Visual Communication:** Emoji-based severity indicators

## Prerequisites
* Python 3.8+
* PostgreSQL
* Africa's Talking account
* Ngrok account (for testing)
* Mobile phone with Safaricom/Airtel line (for testing)

## Installation
1. **Clone the repository**
```
git clone <repository-url>
cd ussd-civic-platform
```

2. **Set up virtual environment**
```
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```
pip install -r requirements.txt
```

4. **Set up environment variables**
```
cp .env.example .env
# Edit .env with your configuration
```

5. **Configure database**
```
# Create PostgreSQL database
createdb ussd_civic
```

6. **Run migrations**
```
python manage.py migrate
```

7. **Create superuser**
```
python manage.py createsuperuser
```

## Configuration
### Environment Variables
Update your `.env` file with the following:
```
DEBUG=True
SECRET_KEY=your-secret-key-here
DATABASE_URL=postgres://username:password@localhost:5432/ussd_civic
AT_USERNAME=your-africa-talking-username
AT_API_KEY=your-africa-talking-api-key
ALLOWED_HOSTS=localhost,127.0.0.1,ngrok.io,.ngrok.io
REDIS_URL=redis://localhost:6379/1  # Optional
```

## Africa's Talking Setup
1. Create an account at [Africa's Talking](https://account.africastalking.com/)
2. Get your API credentials (username and API key)
3. Create a USSD service in the dashboard
4. Note the USSD code assigned to your service

## Testing with Ngrok
1. **Start Django server**
```
python manage.py runserver 0.0.0.0:8000
```

2. **Start Ngrok in a new terminal**
```
ngrok http 8000
```

3. **Configure Africa's Talking callback**
* Use the HTTPS URL provided by ngrok (e.g.  `https://1f2dfb5b07b5.ngrok-free.app/ussd/`)
* Set the callback URL in your Africa's Talking dashboard

4. **Test the USSD service**
* Dial the USSD code from your phone
* You should see the main menu with options

## Testing with Curl
You can simulate USSD requests using curl:
```
# Test GET request (for validation)
curl -X GET https://your-ngrok-url.ngrok.io/ussd/

# Test POST request (simulate USSD interaction)
curl -X POST https://your-ngrok-url.ngrok.io/ussd/ \
  -H "Content-Type: application/json" \
  -d '{
    "sessionId": "test_session_123",
    "phoneNumber": "+254700000000",
    "text": ""
  }'
```

## Database Administration
Access the Django admin interface at `http://localhost:8000/admin` to:
* View and manage reports
* Process fact-check requests
* Manage emergency contacts
* View user statistics

## Architecture
![Architectural Diagram](https://drive.google.com/file/d/1LD4V7S8vr0TqBNUI06TaTYluNYeIBe1G/view?usp=sharing)

## Production Deployment
For production deployment:
1. Set `DEBUG=False` in your environment variables
2. Configure a proper web server (Nginx + Gunicorn)
3. Set up a production PostgreSQL database
4. Use a dedicated Redis instance for session storage
5. Set up SSL certificates for HTTPS
6. Configure proper logging and monitoring
7. Set up back up procedures for the database

## Troubleshooting
### Common Issues
1. **405 Method Not Allowed**
* Ensure your view accepts both GET and POST requests
* Check Africa's Talking is configured to use  POST method

2. **Signature Verification Failed**
* Verify your API key is correct
* Temporarily disable verification for testing

3. **Database Connection Issues**
* Check your PostgreSQL service is running
* Verify database credentials in `.env` file

4. **USSD Not Showing Custom Menu**
* Verify the callback URL in Africa's Talking dashboard
* Check ngrok is forwarding to the correct port

## Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## Support
For support, please open an issue on GitHub

## Acknowledgements
* Africa's Talking for USSD gateway services
* Django framework for the web foundation
* PostgreSQL for reliable data storage
