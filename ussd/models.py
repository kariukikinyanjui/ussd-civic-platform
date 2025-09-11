from django.db import models
from django.utils import timezone

class USSDUser(models.Model):
    LANGUAGES = [
        ('en', 'English'),
        ('sw', 'Kiswahili'),
        ('ki', 'Kikuyu'),
        ('lu', 'Dholuo'),
    ]
    
    phone_number = models.CharField(max_length=15, unique=True)
    name = models.CharField(max_length=100, blank=True, null=True)
    location = models.CharField(max_length=100, blank=True, null=True)
    language = models.CharField(max_length=10, choices=LANGUAGES, default='en')
    registration_date = models.DateTimeField(auto_now_add=True)
    last_active = models.DateTimeField(auto_now=True)
    is_verified = models.BooleanField(default=False)
    session_id = models.CharField(max_length=100, blank=True, null=True)
    
    class Meta:
        verbose_name = "USSD User"
        verbose_name_plural = "USSD Users"
    
    def __str__(self):
        return f"{self.phone_number} ({self.get_language_display()})"
    
    def update_last_active(self):
        """Update the last active timestamp"""
        self.last_active = timezone.now()
        self.save(update_fields=['last_active'])

class Report(models.Model):
    CATEGORY_CHOICES = [
        ('misinformation', 'Electoral Misinformation'),
        ('hate_speech', 'Hate Speech'),
        ('violence', 'Incitemement to Violence'),
        ('emergency', 'Emergency Assistance'),
    ]
    
    SEVERITY_CHOICES = [
        (1, 'Low'),
        (2, 'Medium-Low'),
        (3, 'Medium'),
        (4, 'High'),
        (5, 'Critical'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('reviewed', 'Reviewed'),
        ('action_taken', 'Action Taken'),
        ('resolved', 'Resolved'),
    ]
    
    user = models.ForeignKey(USSDUser, on_delete=models.CASCADE, related_name='reports')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='misinformation')
    description = models.TextField()
    location = models.CharField(max_length=100, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)
    severity = models.IntegerField(choices=SEVERITY_CHOICES, default=3)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    reviewed_by = models.ForeignKey(
        'auth.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='reviewed_reports'
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Incident Report"
        verbose_name_plural = "Incident Reports"
    
    def __str__(self):
        return f"{self.get_category_display()} - {self.user.phone_number} - {self.timestamp.strftime('%Y-%m-%d %H:%M')}"
    
    def get_visual_severity(self):
        """Return visual indicator for severity level"""
        from .utils import generate_visual_code
        return generate_visual_code(self.severity)
    
    def mark_reviewed(self, reviewer, notes=""):
        """Mark report as reviewed"""
        self.status = 'reviewed'
        self.reviewed_by = reviewer
        self.reviewed_at = timezone.now()
        self.notes = notes
        self.save()

class FactCheckRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('invalid', 'Invalid Request'),
    ]
    
    user = models.ForeignKey(USSDUser, on_delete=models.CASCADE, related_name='fact_checks')
    claim = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    verification_result = models.TextField(blank=True, null=True)
    verified_by = models.ForeignKey(
        'auth.User', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='verified_claims'
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    is_accurate = models.BooleanField(null=True, blank=True)
    sources = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Fact Check Request"
        verbose_name_plural = "Fact Check Requests"
    
    def __str__(self):
        return f"Fact check by {self.user.phone_number} - {self.timestamp.strftime('%Y-%m-%d')}"
    
    def complete_verification(self, verifier, result, is_accurate, sources=""):
        """Complete the fact-checking process"""
        self.status = 'completed'
        self.verified_by = verifier
        self.verified_at = timezone.now()
        self.verification_result = result
        self.is_accurate = is_accurate
        self.sources = sources
        self.save()
        
        # Send SMS notification to user
        from .utils import send_sms
        if is_accurate:
            message = f"Fact Check Result: The claim '{self.claim[:50]}...' is ACCURATE. Sources: {sources}"
        else:
            message = f"Fact Check Result: The claim '{self.claim[:50]}...' is INACCURATE. Correct information: {result}"
        
        send_sms(self.user.phone_number, message)

class EmergencyContact(models.Model):
    """Model for storing emergency contact information"""
    region = models.CharField(max_length=100)
    contact_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)
    organization = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Emergency Contact"
        verbose_name_plural = "Emergency Contacts"
    
    def __str__(self):
        return f"{self.contact_name} - {self.region} ({self.organization})"

class MisinformationPattern(models.Model):
    """Model for storing patterns of misinformation for detection"""
    pattern = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=Report.CATEGORY_CHOICES)
    severity = models.IntegerField(choices=Report.SEVERITY_CHOICES, default=3)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Misinformation Pattern"
        verbose_name_plural = "Misinformation Patterns"
    
    def __str__(self):
        return f"{self.pattern} ({self.get_category_display()})"
