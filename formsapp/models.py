from django.db import models
from django.core.validators import RegexValidator, MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
import uuid

# Choice Constants
SEX_CHOICES = [
    ('male', 'Male'),
    ('female', 'Female'),
    ('non-binary', 'Non-binary'),
    ('prefer not to say', 'Prefer not to say'),
]

MARITAL_CHOICES = [
    ('single', 'Single'),
    ('married', 'Married'),
    ('divorced', 'Divorced'),
    ('widowed', 'Widowed'),
]

PREMIUM_CHOICES = [
    ('monthly', 'Monthly'),
    ('quarterly', 'Quarterly'),
    ('annually', 'Annually')
]

RELATIONSHIP_CHOICES = [
    ('spouse', 'Spouse'),
    ('child', 'Child'),
    ('parent', 'Parent'),
    ('sibling', 'Sibling'),
    ('other', 'Other'),
]

# Validators
ssn_validator = RegexValidator(
    regex=r'^\d{3}-?\d{2}-?\d{4}$',
    message='SSN must be in format XXX-XX-XXXX'
)

phone_validator = RegexValidator(
    regex=r'^\+?1?\d{9,15}$',
    message='Phone number must be 9-15 digits'
)

# Base Model with common fields
class BaseModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract = True

# Personal Information Models
class PersonalInfo(BaseModel):
    """Personal identification information"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='personal_info')
    
    full_name = models.CharField(max_length=250)
    ssn = models.CharField("SSN", max_length=11, validators=[ssn_validator], blank=True)
    birth_date = models.DateField(null=True, blank=True)
    sex = models.CharField(max_length=20, choices=SEX_CHOICES, blank=True)
    marital_status = models.CharField(max_length=20, choices=MARITAL_CHOICES, blank=True)
    height = models.CharField(max_length=50, blank=True)
    weight = models.CharField(max_length=50, blank=True)
    
    def __str__(self):
        return self.full_name

class ContactInfo(BaseModel):
    """Contact information"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='contact_info')
    
    email = models.EmailField(blank=True)
    home_phone = models.CharField(max_length=15, validators=[phone_validator], blank=True)
    work_phone = models.CharField(max_length=15, validators=[phone_validator], blank=True)
    mobile_phone = models.CharField(max_length=15, validators=[phone_validator], blank=True)
    
    def __str__(self):
        return f"Contact for {self.submission.personal_info.full_name}"

class Address(BaseModel):
    """Address information"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='address')
    
    street_address = models.CharField(max_length=400, blank=True)
    city = models.CharField(max_length=200, blank=True)
    state = models.CharField(max_length=200, blank=True)
    postal_code = models.CharField(max_length=10, blank=True)
    country = models.CharField(max_length=200, default='United States')
    years_in_address = models.PositiveSmallIntegerField(null=True, blank=True)
    
    def __str__(self):
        return f"{self.street_address}, {self.city}, {self.state}"

# Legal and Identification Models
class DriversLicense(BaseModel):
    """Driver's license information"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='drivers_license')
    
    license_number = models.CharField(max_length=120, blank=True)
    expiration_date = models.DateField(null=True, blank=True)
    
    def __str__(self):
        return f"License for {self.submission.personal_info.full_name}"

class CitizenshipInfo(BaseModel):
    """Citizenship and visa information"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='citizenship_info')
    
    us_citizen = models.BooleanField(null=True, blank=True)
    nationality = models.CharField(max_length=120, blank=True)
    visa_number = models.CharField(max_length=100, blank=True)
    visa_type = models.CharField(max_length=200, blank=True)
    visa_expiration = models.DateField(null=True, blank=True)
    years_in_us = models.CharField(max_length=10, blank=True)  

    def __str__(self):
        return f"Citizenship info for {self.submission.personal_info.full_name}"

# Health and Medical Models
class HealthInfo(BaseModel):
    """Health and lifestyle information"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='health_info')
    
    do_you_smoke = models.BooleanField(null=True, blank=True)
    taking_medications = models.BooleanField(null=True, blank=True)
    personal_physician = models.BooleanField(null=True, blank=True)
    physician_phone = models.CharField(max_length=15, validators=[phone_validator], blank=True)
    date_of_last_visit = models.DateField(null=True, blank=True)
    smoke_details = models.CharField(max_length=200, blank=True)
    last_visit_reason = models.CharField(max_length=200, blank=True)
    last_visit_result = models.CharField(max_length=200, blank=True)
    
    def __str__(self):
        return f"Health info for {self.submission.personal_info.full_name}"

class Medication(BaseModel):
    """Medication information"""
    health_info = models.ForeignKey(HealthInfo, on_delete=models.CASCADE, related_name='medications')
    
    name = models.CharField(max_length=100)
    dosage = models.CharField(max_length=100)
    purpose = models.CharField(max_length=300)
    
    def __str__(self):
        return f"{self.name} - {self.dosage}"

class BloodTestSchedule(BaseModel):
    """Blood test scheduling"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='blood_test_schedule')
    
    scheduled_date = models.DateField(null=True, blank=True)
    scheduled_time = models.TimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Blood test for {self.submission.personal_info.full_name}"

# Beneficiary Models
class Beneficiary(BaseModel):
    """Beneficiary information"""
    submission = models.ForeignKey('Submission', on_delete=models.CASCADE, related_name='beneficiaries')
    
    name = models.CharField(max_length=200)
    relationship = models.CharField(max_length=20, choices=RELATIONSHIP_CHOICES)
    percentage = models.DecimalField(
        max_digits=5, 
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)]
    )
    ssn = models.CharField("SSN", max_length=11, validators=[ssn_validator], blank=True)
    
    class Meta:
        verbose_name_plural = "Beneficiaries"
        ordering = ['percentage', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.percentage}%) - {self.relationship}"
    
    def clean(self):
        # Validate that total percentage doesn't exceed 100%
        total_percentage = sum(
            b.percentage for b in self.submission.beneficiaries.exclude(id=self.id)
        ) + self.percentage
        if total_percentage > 100:
            raise ValidationError('Total beneficiary percentage cannot exceed 100%')

# Insurance and Policy Models
class PolicyInfo(BaseModel):
    """Policy information"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='policy_info')
    
    provider = models.CharField(max_length=250, blank=True)
    initial_face_amount = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    base_insured_rider = models.CharField(max_length=200, blank=True)
    other_rider = models.CharField(max_length=200, blank=True)
    target_points = models.CharField(max_length=200, blank=True)
    premium_frequency = models.CharField(max_length=20, choices=PREMIUM_CHOICES, blank=True)
    draft_date = models.DateField(null=True, blank=True)
    
    def __str__(self):
        return f"Policy for {self.submission.personal_info.full_name}"

class ExistingInsurance(BaseModel):
    """Existing insurance information"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='existing_insurance')
    
    company = models.CharField(max_length=200, blank=True)
    insurance_type = models.CharField(max_length=100, blank=True)
    issue_date = models.DateField(null=True, blank=True)
    amount = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    
    def __str__(self):
        return f"Existing insurance for {self.submission.personal_info.full_name}"

# Financial Models
class BankingInfo(BaseModel):
    """Banking information for payments"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='banking_info')
    
    bank_name = models.CharField(max_length=100, blank=True)
    routing_number = models.CharField(max_length=9, blank=True)
    account_number = models.CharField(max_length=20, blank=True)
    
    def __str__(self):
        return f"Banking info for {self.submission.personal_info.full_name}"

# Employment Models
class EmploymentInfo(BaseModel):
    """Employment and income information"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='employment_info')

    employer = models.CharField(max_length=200, blank=True)
    employer_address = models.CharField(max_length=400, blank=True)
    occupation = models.CharField(max_length=200, blank=True)
    years_at_employer = models.PositiveSmallIntegerField(null=True, blank=True)

    annual_income_current = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    annual_income_previous = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)
    net_worth = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return f"Employment for {self.submission.personal_info.full_name}"

# Policy Owner Models
class PolicyOwner(BaseModel):
    """Policy owner (if different from proposed insured)"""
    submission = models.OneToOneField('Submission', on_delete=models.CASCADE, related_name='policy_owner')

    name = models.CharField(max_length=250, blank=True)
    relationship = models.CharField(max_length=100, blank=True)
    dl_exp_date = models.DateField(null=True, blank=True)

    address = models.CharField(max_length=400, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=20, blank=True, validators=[phone_validator])
    ssn = models.CharField("SSN", max_length=11, validators=[ssn_validator], blank=True)

    employer = models.CharField(max_length=200, blank=True)
    occupation = models.CharField(max_length=200, blank=True)
    income = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return f"Policy Owner for {self.submission.personal_info.full_name}"

# Main Submission Model 
class Submission(BaseModel):
    """Main submission model that ties everything together"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    
    # Status tracking
    status = models.CharField(max_length=20, choices=[
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('under_review', 'Under Review'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ], default='draft')
    
    # Certification
    certified = models.BooleanField(default=False)
    certification_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        if hasattr(self, 'personal_info'):
            return f"Submission for {self.personal_info.full_name}"
        return f"Submission {self.id}"
    
    def get_total_beneficiary_percentage(self):
        """Calculate total beneficiary percentage"""
        return sum(beneficiary.percentage for beneficiary in self.beneficiaries.all())
    
    def is_beneficiary_percentage_valid(self):
        """Check if beneficiary percentages are valid"""
        total = self.get_total_beneficiary_percentage()
        return 0 <= total <= 100
    
    def clean(self):
        if not self.is_beneficiary_percentage_valid():
            raise ValidationError('Total beneficiary percentage must be between 0 and 100%')
    
    # Helper methods to access related data
    @property
    def full_name(self):
        """Get full name from personal info"""
        if hasattr(self, 'personal_info'):
            return self.personal_info.full_name
        return "Unknown"
    
    @property
    def email(self):
        """Get email from contact info"""
        if hasattr(self, 'contact_info'):
            return self.contact_info.email
        return None
    
    @property
    def phone(self):
        """Get primary phone from contact info"""
        if hasattr(self, 'contact_info'):
            return self.contact_info.mobile_phone or self.contact_info.home_phone
        return None

