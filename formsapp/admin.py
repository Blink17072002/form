from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Submission, PersonalInfo, ContactInfo, Address, DriversLicense,
    CitizenshipInfo, HealthInfo, Medication, Beneficiary, PolicyInfo,
    ExistingInsurance, BloodTestSchedule, BankingInfo,
    EmploymentInfo, PolicyOwner
)

# Inline Admin Classes
class PersonalInfoInline(admin.StackedInline):
    model = PersonalInfo
    extra = 0
    fields = ('full_name', 'ssn', 'birth_date', 'sex', 'marital_status')

class ContactInfoInline(admin.StackedInline):
    model = ContactInfo
    extra = 0
    fields = ('email', 'home_phone', 'work_phone', 'mobile_phone')

class AddressInline(admin.StackedInline):
    model = Address
    extra = 0
    fields = ('street_address', 'city', 'state', 'postal_code', 'country', 'years_in_address')

class DriversLicenseInline(admin.StackedInline):
    model = DriversLicense
    extra = 0
    fields = ('license_number', 'expiration_date')

class CitizenshipInfoInline(admin.StackedInline):
    model = CitizenshipInfo
    extra = 0
    fields = ('us_citizen', 'nationality', 'visa_number', 'visa_type', 'visa_expiration')

class MedicationInline(admin.TabularInline):
    model = Medication
    extra = 0
    fields = ('name', 'dosage', 'purpose')
    readonly_fields = ('created_at', 'updated_at')

class HealthInfoInline(admin.StackedInline):
    model = HealthInfo
    extra = 0
    fields = ('do_you_smoke', 'taking_medications', 'personal_physician', 'physician_phone', 'date_of_last_visit')
    inlines = [MedicationInline]  # This won't work - Django doesn't support nested inlines

class PolicyInfoInline(admin.StackedInline):
    model = PolicyInfo
    extra = 0
    fields = ('provider', 'initial_face_amount', 'base_insured_rider', 'other_rider', 'target_points', 'premium_frequency', 'draft_date')

class ExistingInsuranceInline(admin.StackedInline):
    model = ExistingInsurance
    extra = 0
    fields = ('company', 'insurance_type', 'issue_date', 'amount')

class BloodTestScheduleInline(admin.StackedInline):
    model = BloodTestSchedule
    extra = 0
    fields = ('scheduled_date', 'scheduled_time')

class BankingInfoInline(admin.StackedInline):
    model = BankingInfo
    extra = 0
    fields = ('bank_name', 'routing_number', 'account_number')

class BeneficiaryInline(admin.TabularInline):
    model = Beneficiary
    extra = 0
    fields = ('name', 'relationship', 'percentage', 'ssn')
    readonly_fields = ('created_at', 'updated_at')

class EmploymentInfoInline(admin.StackedInline):
    model = EmploymentInfo
    extra = 0
    fields = ('employer','employer_address','occupation','years_at_employer',
              'annual_income_current','annual_income_previous','net_worth')

class PolicyOwnerInline(admin.StackedInline):
    model = PolicyOwner
    extra = 0
    fields = ('name','relationship','dl_exp_date','address','birth_date',
              'phone','ssn','employer','occupation','income')

# Main Admin Classes
@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'get_full_name', 'get_email',
        'get_employer',
        'get_years_in_us',
        'status', 'certified', 'created_at'
    )
    list_filter = ('status', 'certified', 'created_at')
    search_fields = ('id', 'personal_info__full_name', 'contact_info__email')
    readonly_fields = ('id', 'created_at', 'updated_at', 'certification_date')
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Status & Certification', {
            'fields': ('status', 'certified', 'certification_date')
        }),
        ('User & Metadata', {
            'fields': ('user', 'id', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    inlines = [
        PersonalInfoInline,
        ContactInfoInline,
        AddressInline,
        DriversLicenseInline,
        CitizenshipInfoInline,
        HealthInfoInline,
        EmploymentInfoInline,
        PolicyOwnerInline,
        PolicyInfoInline,
        ExistingInsuranceInline,
        BloodTestScheduleInline,
        BankingInfoInline,
        BeneficiaryInline,
    ]
    
    def get_full_name(self, obj):
        return getattr(getattr(obj, 'personal_info', None), 'full_name', '')
    get_full_name.short_description = "Full Name"
    get_full_name.admin_order_field = 'personal_info__full_name'
    
    def get_email(self, obj):
        return getattr(getattr(obj, 'contact_info', None), 'email', '')
    get_email.short_description = "Email"
    get_email.admin_order_field = 'contact_info__email'

    def get_employer(self, obj):
        return getattr(getattr(obj, 'employment_info', None), 'employer', '')
    get_employer.short_description = "Employer"

    def get_years_in_us(self, obj):
        return getattr(getattr(obj, 'citizenship_info', None), 'years_in_us', '')
    get_years_in_us.short_description = "Years in US"

@admin.register(Beneficiary)
class BeneficiaryAdmin(admin.ModelAdmin):
    list_display = ('name', 'relationship', 'percentage', 'get_submission_name', 'created_at')
    list_filter = ('relationship', 'created_at')
    search_fields = ('name', 'submission__personal_info__full_name')
    readonly_fields = ('created_at', 'updated_at')
    
    def get_submission_name(self, obj):
        if obj.submission and hasattr(obj.submission, 'personal_info'):
            return obj.submission.personal_info.full_name
        return "Unknown"
    get_submission_name.short_description = "Submission"
    get_submission_name.admin_order_field = 'submission__personal_info__full_name'

@admin.register(Medication)
class MedicationAdmin(admin.ModelAdmin):
    list_display = ('name', 'dosage', 'purpose', 'get_submission_name', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('name', 'health_info__submission__personal_info__full_name')
    readonly_fields = ('created_at', 'updated_at')
    
    def get_submission_name(self, obj):
        if obj.health_info and obj.health_info.submission and hasattr(obj.health_info.submission, 'personal_info'):
            return obj.health_info.submission.personal_info.full_name
        return "Unknown"
    get_submission_name.short_description = "Submission"
    get_submission_name.admin_order_field = 'health_info__submission__personal_info__full_name'

# Register other models with basic admin
@admin.register(PersonalInfo)
class PersonalInfoAdmin(admin.ModelAdmin):
    list_display = ('full_name', 'birth_date', 'sex', 'marital_status', 'get_submission_id')
    list_filter = ('sex', 'marital_status', 'created_at')
    search_fields = ('full_name', 'ssn')
    readonly_fields = ('created_at', 'updated_at')
    
    def get_submission_id(self, obj):
        return obj.submission.id if obj.submission else "No submission"
    get_submission_id.short_description = "Submission ID"

@admin.register(ContactInfo)
class ContactInfoAdmin(admin.ModelAdmin):
    list_display = ('get_submission_name', 'email', 'mobile_phone', 'home_phone')
    search_fields = ('email', 'mobile_phone', 'home_phone')
    readonly_fields = ('created_at', 'updated_at')
    
    def get_submission_name(self, obj):
        if obj.submission and hasattr(obj.submission, 'personal_info'):
            return obj.submission.personal_info.full_name
        return "Unknown"
    get_submission_name.short_description = "Submission"

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = ('get_submission_name', 'city', 'state', 'country')
    list_filter = ('state', 'country', 'created_at')
    search_fields = ('street_address', 'city', 'state')
    readonly_fields = ('created_at', 'updated_at')
    
    def get_submission_name(self, obj):
        if obj.submission and hasattr(obj.submission, 'personal_info'):
            return obj.submission.personal_info.full_name
        return "Unknown"
    get_submission_name.short_description = "Submission"

@admin.register(HealthInfo)
class HealthInfoAdmin(admin.ModelAdmin):
    list_display = ('get_submission_name', 'do_you_smoke', 'taking_medications', 'personal_physician')
    list_filter = ('do_you_smoke', 'taking_medications', 'personal_physician', 'created_at')
    readonly_fields = ('created_at', 'updated_at')
    inlines = [MedicationInline]  # Medications are managed through HealthInfo
    
    def get_submission_name(self, obj):
        if obj.submission and hasattr(obj.submission, 'personal_info'):
            return obj.submission.personal_info.full_name
        return "Unknown"
    get_submission_name.short_description = "Submission"

@admin.register(PolicyInfo)
class PolicyInfoAdmin(admin.ModelAdmin):
    list_display = ('get_submission_name', 'provider', 'initial_face_amount', 'premium_frequency')
    list_filter = ('premium_frequency', 'created_at')
    search_fields = ('provider',)
    readonly_fields = ('created_at', 'updated_at')
    
    def get_submission_name(self, obj):
        if obj.submission and hasattr(obj.submission, 'personal_info'):
            return obj.submission.personal_info.full_name
        return "Unknown"
    get_submission_name.short_description = "Submission"

@admin.register(BankingInfo)
class BankingInfoAdmin(admin.ModelAdmin):
    list_display = ('get_submission_name', 'bank_name', 'routing_number', 'account_number')
    search_fields = ('bank_name', 'routing_number')
    readonly_fields = ('created_at', 'updated_at')
    
    def get_submission_name(self, obj):
        if obj.submission and hasattr(obj.submission, 'personal_info'):
            return obj.submission.personal_info.full_name
        return "Unknown"
    get_submission_name.short_description = "Submission"

# Register remaining models with basic admin
admin.site.register(DriversLicense)
admin.site.register(CitizenshipInfo)
admin.site.register(ExistingInsurance)
admin.site.register(BloodTestSchedule)

# Optionally register EmploymentInfo/PolicyOwner for direct management pages:
@admin.register(EmploymentInfo)
class EmploymentInfoAdmin(admin.ModelAdmin):
    list_display = ('get_submission', 'employer', 'years_at_employer', 'annual_income_current')
    search_fields = ('submission__personal_info__full_name','employer')

    def get_submission(self, obj):
        return obj.submission.personal_info.full_name if hasattr(obj.submission, 'personal_info') else obj.submission_id
    get_submission.short_description = "Submission"

@admin.register(PolicyOwner)
class PolicyOwnerAdmin(admin.ModelAdmin):
    list_display = ('get_submission', 'name', 'relationship', 'phone')
    search_fields = ('name','submission__personal_info__full_name')

    def get_submission(self, obj):
        return obj.submission.personal_info.full_name if hasattr(obj.submission, 'personal_info') else obj.submission_id
    get_submission.short_description = "Submission"
