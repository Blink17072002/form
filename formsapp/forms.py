from django import forms
from .models import (
    Submission, PersonalInfo, ContactInfo, Address, DriversLicense,
    CitizenshipInfo, HealthInfo, Medication, Beneficiary, PolicyInfo,
    ExistingInsurance, BloodTestSchedule, BankingInfo,
    EmploymentInfo, PolicyOwner,
    SEX_CHOICES, MARITAL_CHOICES, RELATIONSHIP_CHOICES
)

class DateInput(forms.DateInput):
    input_type = 'date'

class TimeInput(forms.TimeInput):
    input_type = 'time'

class SubmissionForm(forms.ModelForm):
    YES_NO_RADIO = (
        ('yes', 'Yes'),
        ('no', 'No'),
    )

    # Personal Information
    full_name = forms.CharField(max_length=250, required=True)
    ssn = forms.CharField(max_length=11, required=False, label="SSN")
    birth_date = forms.DateField(required=False, widget=DateInput())
    sex = forms.ChoiceField(choices=SEX_CHOICES, widget=forms.RadioSelect, required=False)
    marital_status = forms.ChoiceField(choices=MARITAL_CHOICES, widget=forms.Select, required=False)
    height = forms.CharField(max_length=50, required=False)
    weight = forms.CharField(max_length=50, required=False)

    # Contact Information
    email = forms.EmailField(required=False)
    home_phone = forms.CharField(max_length=15, required=False)
    work_phone = forms.CharField(max_length=15, required=False)
    mobile_phone = forms.CharField(max_length=15, required=False)

    # Address Information
    street_address = forms.CharField(max_length=400, required=False)
    city = forms.CharField(max_length=200, required=False)
    state = forms.CharField(max_length=200, required=False)
    postal_code = forms.CharField(max_length=10, required=False)
    country = forms.CharField(max_length=200, required=False, initial='United States')
    years_in_address = forms.IntegerField(required=False, min_value=0)

    # Driver's License
    drivers_license_no = forms.CharField(max_length=120, required=False, label="Driver's License Number")
    drivers_license_exp = forms.DateField(required=False, widget=DateInput(), label="License Expiration")

    # Citizenship/Visa
    us_citizen = forms.ChoiceField(choices=YES_NO_RADIO, widget=forms.RadioSelect, required=False, label="US Citizen?")
    nationality = forms.CharField(max_length=120, required=False)
    visa_number = forms.CharField(max_length=100, required=False)
    visa_type = forms.CharField(max_length=200, required=False)
    visa_expiration = forms.DateField(required=False, widget=DateInput())
    years_in_us = forms.CharField(max_length=10, required=False, label='Years residing in the US (type "birth" if born)')

    # Health Information
    do_you_smoke = forms.ChoiceField(choices=YES_NO_RADIO, widget=forms.RadioSelect, required=False, label="Do you smoke?")
    taking_medications = forms.ChoiceField(choices=YES_NO_RADIO, widget=forms.RadioSelect, required=False, label="Taking any medication?")
    personal_physician = forms.ChoiceField(choices=YES_NO_RADIO, widget=forms.RadioSelect, required=False, label="Personal physician?")
    personal_physician_number = forms.CharField(max_length=50, required=False, label="Physician Phone")
    date_of_last_visit = forms.DateField(required=False, widget=DateInput())

    # Policy Information
    policy_provider = forms.CharField(max_length=250, required=False)
    initial_face_amount = forms.DecimalField(max_digits=14, decimal_places=2, required=False)
    base_insured_rider = forms.CharField(max_length=200, required=False)
    other_rider = forms.CharField(max_length=200, required=False)
    target_points = forms.CharField(max_length=200, required=False)
    premium_frequency = forms.ChoiceField(choices=[
        ('monthly', 'Monthly'),
        ('quarterly', 'Quarterly'),
        ('annually', 'Annually')
    ], required=False)
    draft_date = forms.DateField(required=False, widget=DateInput())

    # Existing Insurance
    insurance_company = forms.CharField(max_length=200, required=False)
    insurance_type = forms.CharField(max_length=100, required=False)
    issue_date = forms.DateField(required=False, widget=DateInput())
    amount = forms.DecimalField(max_digits=14, decimal_places=2, required=False)

    # Blood Test Schedule
    blood_test_schedule_date = forms.DateField(required=False, widget=DateInput())
    blood_test_schedule_time = forms.TimeField(required=False, widget=TimeInput())

    # Banking Information
    bank_name = forms.CharField(max_length=100, required=False)
    routing_number = forms.CharField(max_length=9, required=False)
    account_number = forms.CharField(max_length=20, required=False)

    # Employment section
    employer = forms.CharField(max_length=200, required=False)
    employer_address = forms.CharField(max_length=400, required=False)
    occupation = forms.CharField(max_length=200, required=False)
    years_at_employer = forms.IntegerField(required=False, min_value=0)

    annual_income_current = forms.DecimalField(max_digits=14, decimal_places=2, required=False)
    annual_income_previous = forms.DecimalField(max_digits=14, decimal_places=2, required=False)
    net_worth = forms.DecimalField(max_digits=14, decimal_places=2, required=False)

    # Health extras
    smoke_details = forms.CharField(max_length=200, required=False, label="If yes, type & when last used")
    last_visit_reason = forms.CharField(max_length=200, required=False, label="Reason")
    last_visit_result = forms.CharField(max_length=200, required=False, label="Result")

    # Policy Owner block
    po_name = forms.CharField(max_length=250, required=False, label="Name")
    po_relationship = forms.CharField(max_length=100, required=False, label="Rel'p to Insured")
    po_dl_exp_date = forms.DateField(required=False, widget=DateInput(), label="DL# Exp Date")

    po_address = forms.CharField(max_length=400, required=False, label="Address")
    po_birth_date = forms.DateField(required=False, widget=DateInput(), label="Birth Date")
    po_phone = forms.CharField(max_length=20, required=False, label="Phone")
    po_ssn = forms.CharField(max_length=11, required=False, label="SSN")

    po_employer = forms.CharField(max_length=200, required=False, label="Employer")
    po_occupation = forms.CharField(max_length=200, required=False, label="Occupation")
    po_income = forms.DecimalField(max_digits=14, decimal_places=2, required=False, label="Income")

    # Beneficiaries and Medications (text areas for simple input)
    beneficiaries_text = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 4, 'placeholder': 'Name|Relationship|Percentage\nExample: John Doe|spouse|50'}),
        label="Beneficiaries (one per line: name|relationship|percentage)"
    )

    medications_text = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={'rows': 3, 'placeholder': 'Name|Dosage|Purpose\nExample: Aspirin|100mg|Pain relief'}),
        label="Medications (one per line: name|dosage|purpose)"
    )

    certified = forms.BooleanField(
        required=True,
        label="I certify that the information provided is correct",
        error_messages={'required': 'You must check this box to submit.'},
    )

    class Meta:
        model = Submission
        fields = ['certified']  # keep 'status' OUT of the public form

    def clean(self):
        cleaned_data = super().clean()

        # Convert yes/no strings to booleans
        def yn_to_bool(value):
            if value == 'yes':
                return True
            elif value == 'no':
                return False
            return None

        for field in ['us_citizen', 'do_you_smoke', 'taking_medications', 'personal_physician']:
            if field in cleaned_data:
                cleaned_data[field] = yn_to_bool(cleaned_data.get(field))

        return cleaned_data

    def clean_certified(self):
        if not self.cleaned_data.get('certified'):
            raise forms.ValidationError('You must check this box to submit.')
        return True

    def save(self, commit=True):
        submission = super().save(commit=commit)
        # ensure new public submissions enter the workflow as "submitted"
        submission.status = 'submitted'
        if commit:
            submission.save()

        if commit:
            # PersonalInfo
            PersonalInfo.objects.update_or_create(
                submission=submission,
                defaults={
                    'full_name': self.cleaned_data.get('full_name', ''),
                    'ssn': self.cleaned_data.get('ssn', ''),
                    'birth_date': self.cleaned_data.get('birth_date'),
                    'sex': self.cleaned_data.get('sex', ''),
                    'marital_status': self.cleaned_data.get('marital_status', ''),
                    'height': self.cleaned_data.get('height', ''),
                    'weight': self.cleaned_data.get('weight', ''),
                }
            )

            # ContactInfo
            ContactInfo.objects.update_or_create(
                submission=submission,
                defaults={
                    'email': self.cleaned_data.get('email', ''),
                    'home_phone': self.cleaned_data.get('home_phone', ''),
                    'work_phone': self.cleaned_data.get('work_phone', ''),
                    'mobile_phone': self.cleaned_data.get('mobile_phone', ''),
                }
            )

            # Address (home/mailing)
            Address.objects.update_or_create(
                submission=submission,
                defaults={
                    'street_address': self.cleaned_data.get('street_address', ''),
                    'city': self.cleaned_data.get('city', ''),
                    'state': self.cleaned_data.get('state', ''),
                    'postal_code': self.cleaned_data.get('postal_code', ''),
                    'country': self.cleaned_data.get('country', 'United States'),
                    'years_in_address': self.cleaned_data.get('years_in_address'),
                }
            )

            # DriversLicense
            DriversLicense.objects.update_or_create(
                submission=submission,
                defaults={
                    'license_number': self.cleaned_data.get('drivers_license_no', ''),
                    'expiration_date': self.cleaned_data.get('drivers_license_exp'),
                }
            )

            # Citizenship
            CitizenshipInfo.objects.update_or_create(
                submission=submission,
                defaults={
                    'us_citizen': self.cleaned_data.get('us_citizen'),
                    'nationality': self.cleaned_data.get('nationality', ''),
                    'visa_number': self.cleaned_data.get('visa_number', ''),
                    'visa_type': self.cleaned_data.get('visa_type', ''),
                    'visa_expiration': self.cleaned_data.get('visa_expiration'),
                    'years_in_us': self.cleaned_data.get('years_in_us', ''),
                }
            )

            # HealthInfo
            health_info, _ = HealthInfo.objects.update_or_create(
                submission=submission,
                defaults={
                    'do_you_smoke': self.cleaned_data.get('do_you_smoke'),
                    'taking_medications': self.cleaned_data.get('taking_medications'),
                    'personal_physician': self.cleaned_data.get('personal_physician'),
                    'physician_phone': self.cleaned_data.get('personal_physician_number', ''),
                    'date_of_last_visit': self.cleaned_data.get('date_of_last_visit'),
                    'smoke_details': self.cleaned_data.get('smoke_details', ''),
                    'last_visit_reason': self.cleaned_data.get('last_visit_reason', ''),
                    'last_visit_result': self.cleaned_data.get('last_visit_result', ''),
                }
            )

            # EmploymentInfo
            EmploymentInfo.objects.update_or_create(
                submission=submission,
                defaults={
                    'employer': self.cleaned_data.get('employer', ''),
                    'employer_address': self.cleaned_data.get('employer_address', ''),
                    'occupation': self.cleaned_data.get('occupation', ''),
                    'years_at_employer': self.cleaned_data.get('years_at_employer'),
                    'annual_income_current': self.cleaned_data.get('annual_income_current'),
                    'annual_income_previous': self.cleaned_data.get('annual_income_previous'),
                    'net_worth': self.cleaned_data.get('net_worth'),
                }
            )

            # PolicyInfo
            PolicyInfo.objects.update_or_create(
                submission=submission,
                defaults={
                    'provider': self.cleaned_data.get('policy_provider', ''),
                    'initial_face_amount': self.cleaned_data.get('initial_face_amount'),
                    'base_insured_rider': self.cleaned_data.get('base_insured_rider', ''),
                    'other_rider': self.cleaned_data.get('other_rider', ''),
                    'target_points': self.cleaned_data.get('target_points', ''),
                    'premium_frequency': self.cleaned_data.get('premium_frequency', ''),
                    'draft_date': self.cleaned_data.get('draft_date'),
                }
            )

            # Existing Insurance
            ExistingInsurance.objects.update_or_create(
                submission=submission,
                defaults={
                    'company': self.cleaned_data.get('insurance_company', ''),
                    'insurance_type': self.cleaned_data.get('insurance_type', ''),
                    'issue_date': self.cleaned_data.get('issue_date'),
                    'amount': self.cleaned_data.get('amount'),
                }
            )

            # Blood Test Schedule
            BloodTestSchedule.objects.update_or_create(
                submission=submission,
                defaults={
                    'scheduled_date': self.cleaned_data.get('blood_test_schedule_date'),
                    'scheduled_time': self.cleaned_data.get('blood_test_schedule_time'),
                }
            )

            # Banking
            BankingInfo.objects.update_or_create(
                submission=submission,
                defaults={
                    'bank_name': self.cleaned_data.get('bank_name', ''),
                    'routing_number': self.cleaned_data.get('routing_number', ''),
                    'account_number': self.cleaned_data.get('account_number', ''),
                }
            )

            # Policy Owner
            PolicyOwner.objects.update_or_create(
                submission=submission,
                defaults={
                    'name': self.cleaned_data.get('po_name', ''),
                    'relationship': self.cleaned_data.get('po_relationship', ''),
                    'dl_exp_date': self.cleaned_data.get('po_dl_exp_date'),
                    'address': self.cleaned_data.get('po_address', ''),
                    'birth_date': self.cleaned_data.get('po_birth_date'),
                    'phone': self.cleaned_data.get('po_phone', ''),
                    'ssn': self.cleaned_data.get('po_ssn', ''),
                    'employer': self.cleaned_data.get('po_employer', ''),
                    'occupation': self.cleaned_data.get('po_occupation', ''),
                    'income': self.cleaned_data.get('po_income'),
                }
            )

            # Beneficiaries (unchanged)
            beneficiaries_text = self.cleaned_data.get('beneficiaries_text', '').strip()
            if beneficiaries_text:
                # Clear existing beneficiaries
                submission.beneficiaries.all().delete()

                for line in [l.strip() for l in beneficiaries_text.splitlines() if l.strip()]:
                    parts = [p.strip() for p in line.split('|')]
                    if len(parts) >= 3:
                        try:
                            Beneficiary.objects.create(
                                submission=submission,
                                name=parts[0],
                                relationship=parts[1],
                                percentage=float(parts[2])
                            )
                        except (ValueError, IndexError):
                            continue

            # Handle Medications
            medications_text = self.cleaned_data.get('medications_text', '').strip()
            if medications_text:
                # Clear existing medications
                health_info.medications.all().delete()

                for line in [l.strip() for l in medications_text.splitlines() if l.strip()]:
                    parts = [p.strip() for p in line.split('|')]
                    if len(parts) >= 3:
                        Medication.objects.create(
                            health_info=health_info,
                            name=parts[0],
                            dosage=parts[1],
                            purpose=parts[2]
                        )

        return submission