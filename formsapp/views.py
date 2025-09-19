from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import permission_required, login_required
from django.http import HttpResponse, JsonResponse
from django.contrib import messages
from django.db.models import Q
from .forms import SubmissionForm
from .models import Submission, PersonalInfo, ContactInfo
import csv
import uuid
from django.utils.timezone import localtime
from functools import wraps
from django.conf import settings

def dashboard_pass_required(view_func):
    @wraps(view_func)
    def _wrapped(request, *args, **kwargs):
        if request.session.get('dashboard_authed'):
            return view_func(request, *args, **kwargs)
        next_url = request.get_full_path()
        return redirect(f"/dashboard/login/?next={next_url}")
    return _wrapped

def dashboard_login(request):
    if request.method == 'POST':
        if request.POST.get('passcode') == settings.DASHBOARD_PASS:
            request.session['dashboard_authed'] = True
            return redirect(request.GET.get('next') or 'admin_dashboard')
        messages.error(request, 'Invalid passcode')
    return render(request, 'formsapp/dashboard_login.html')

def dashboard_logout(request):
    request.session.pop('dashboard_authed', None)
    return redirect('dashboard_login')


def home(request):
    return redirect('submit')

def submit_view(request):
    """Form submission view - now the main landing page"""
    if request.method == 'POST':
        form = SubmissionForm(request.POST)
        if form.is_valid():
            submission = form.save()
            messages.success(request, 'Your submission has been received successfully!')
            return redirect('submission_success', submission_id=submission.id)
        else:
            print(form.errors.as_json()) 
    else:
        form = SubmissionForm()
    
    return render(request, 'formsapp/form_page.html', {'form': form})

def submission_success(request, submission_id):
    """Success page after form submission"""
    submission = get_object_or_404(Submission, id=submission_id)
    return render(request, 'formsapp/success.html', {'submission': submission})


@dashboard_pass_required
def admin_dashboard(request):
    """Admin dashboard to view all submissions"""
    entries = (
        Submission.objects
        .select_related(
            'personal_info',
            'contact_info',
            'citizenship_info',
            'employment_info',
            'policy_owner'
        )
        .order_by('-created_at')
    )
    
    # Add search functionality
    search_query = request.GET.get('search', '')
    if search_query:
        entries = entries.filter(
            Q(personal_info__full_name__icontains=search_query) |
            Q(contact_info__email__icontains=search_query) |
            Q(id__icontains=search_query)
        )
    
    # status filter
    status_filter = request.GET.get('status', '')
    if status_filter:
        entries = entries.filter(status=status_filter)
    
    context = {
        'entries': entries,
        'search_query': search_query,
        'status_filter': status_filter,
        'status_choices': Submission._meta.get_field('status').choices,
    }
    
    return render(request, 'formsapp/admin_list.html', context)


@dashboard_pass_required
def submission_detail(request, submission_id):
    """Detailed view of a single submission"""
    submission = get_object_or_404(Submission, id=submission_id)
    
    context = {
        'submission': submission,
        'personal_info': getattr(submission, 'personal_info', None),
        'contact_info': getattr(submission, 'contact_info', None),
        'address': getattr(submission, 'address', None),
        'drivers_license': getattr(submission, 'drivers_license', None),
        'citizenship_info': getattr(submission, 'citizenship_info', None),
        'health_info': getattr(submission, 'health_info', None),
        'policy_info': getattr(submission, 'policy_info', None),
        'existing_insurance': getattr(submission, 'existing_insurance', None),
        'blood_test_schedule': getattr(submission, 'blood_test_schedule', None),
        'banking_info': getattr(submission, 'banking_info', None),
        'beneficiaries': submission.beneficiaries.all(),
        'medications': getattr(submission.health_info, 'medications', []) if hasattr(submission, 'health_info') and submission.health_info else [],
    }
    
    return render(request, 'formsapp/submission_detail.html', context)

@dashboard_pass_required
def export_csv(request):
    qs = (Submission.objects
          .select_related(
              'personal_info','contact_info','address','drivers_license',
              'citizenship_info','health_info','policy_info','existing_insurance',
              'blood_test_schedule','banking_info','employment_info','policy_owner'
          )
          .prefetch_related('beneficiaries','health_info__medications')
          .order_by('-created_at'))

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="submissions.csv"'
    w = csv.writer(response)

    # header (covers all sections; adjust/order as you like)
    w.writerow([
        'id','status','certified','certification_date','created_at','updated_at',
        # Personal
        'full_name','ssn','birth_date','sex','marital_status','height','weight',
        # Contact
        'email','home_phone','work_phone','mobile_phone',
        # Address
        'street_address','city','state','postal_code','country','years_in_address',
        # License
        'license_number','license_expiration',
        # Citizenship
        'us_citizen','nationality','visa_number','visa_type','visa_expiration','years_in_us',
        # Health
        'do_you_smoke','smoke_details','taking_medications','personal_physician',
        'physician_phone','date_of_last_visit','last_visit_reason','last_visit_result',
        # Employment
        'employer','employer_address','occupation','years_at_employer',
        'annual_income_current','annual_income_previous','net_worth',
        # Policy owner
        'po_name','po_relationship','po_dl_exp_date','po_address','po_birth_date',
        'po_phone','po_ssn','po_employer','po_occupation','po_income',
        # Policy info
        'policy_provider','initial_face_amount','base_insured_rider','other_rider',
        'target_points','premium_frequency','draft_date',
        # Existing insurance
        'ins_company','ins_type','ins_issue_date','ins_amount',
        # Blood test
        'blood_date','blood_time',
        # Banking
        'bank_name','routing_number','account_number',
        # Collections (flattened)
        'beneficiaries','medications'
    ])

    for s in qs:
        pi, ci, addr = s.personal_info, s.contact_info, s.address
        dl, cz, hi = s.drivers_license, s.citizenship_info, s.health_info
        pol, exi, bt, bk = s.policy_info, s.existing_insurance, s.blood_test_schedule, s.banking_info
        emp, pown = s.employment_info, s.policy_owner

        beneficiaries = '; '.join([f'{b.name}|{b.relationship}|{b.percentage}%' for b in s.beneficiaries.all()])
        meds = '; '.join([f'{m.name}|{m.dosage}|{m.purpose}' for m in (hi.medications.all() if hi else [])])

        w.writerow([
            str(s.id), s.status, 'Yes' if s.certified else 'No',
            s.certification_date.isoformat() if s.certification_date else '',
            localtime(s.created_at).isoformat(), localtime(s.updated_at).isoformat(),
            # Personal
            getattr(pi,'full_name',''), getattr(pi,'ssn',''),
            getattr(pi,'birth_date','') or '', getattr(pi,'sex',''), getattr(pi,'marital_status',''),
            getattr(pi,'height',''), getattr(pi,'weight',''),
            # Contact
            getattr(ci,'email',''), getattr(ci,'home_phone',''), getattr(ci,'work_phone',''), getattr(ci,'mobile_phone',''),
            # Address
            getattr(addr,'street_address',''), getattr(addr,'city',''), getattr(addr,'state',''),
            getattr(addr,'postal_code',''), getattr(addr,'country',''),
            getattr(addr,'years_in_address',''),
            # License
            getattr(dl,'license_number',''), getattr(dl,'expiration_date','') or '',
            # Citizenship
            '' if cz is None else ('Yes' if cz.us_citizen is True else ('No' if cz.us_citizen is False else '')),
            getattr(cz,'nationality',''), getattr(cz,'visa_number',''), getattr(cz,'visa_type',''),
            getattr(cz,'visa_expiration','') or '', getattr(cz,'years_in_us',''),
            # Health
            '' if hi is None else ('Yes' if hi.do_you_smoke is True else ('No' if hi.do_you_smoke is False else '')),
            getattr(hi,'smoke_details',''),
            '' if hi is None else ('Yes' if hi.taking_medications is True else ('No' if hi.taking_medications is False else '')),
            '' if hi is None else ('Yes' if hi.personal_physician is True else ('No' if hi.personal_physician is False else '')),
            getattr(hi,'physician_phone',''), getattr(hi,'date_of_last_visit','') or '',
            getattr(hi,'last_visit_reason',''), getattr(hi,'last_visit_result',''),
            # Employment
            getattr(emp,'employer',''), getattr(emp,'employer_address',''),
            getattr(emp,'occupation',''), getattr(emp,'years_at_employer',''),
            getattr(emp,'annual_income_current',''), getattr(emp,'annual_income_previous',''), getattr(emp,'net_worth',''),
            # Policy owner
            getattr(pown,'name',''), getattr(pown,'relationship',''), getattr(pown,'dl_exp_date','') or '',
            getattr(pown,'address',''), getattr(pown,'birth_date','') or '',
            getattr(pown,'phone',''), getattr(pown,'ssn',''), getattr(pown,'employer',''),
            getattr(pown,'occupation',''), getattr(pown,'income',''),
            # Policy info
            getattr(pol,'provider',''), getattr(pol,'initial_face_amount',''),
            getattr(pol,'base_insured_rider',''), getattr(pol,'other_rider',''),
            getattr(pol,'target_points',''), getattr(pol,'premium_frequency',''),
            getattr(pol,'draft_date','') or '',
            # Existing insurance
            getattr(exi,'company',''), getattr(exi,'insurance_type',''),
            getattr(exi,'issue_date','') or '', getattr(exi,'amount',''),
            # Blood test
            getattr(bt,'scheduled_date','') or '', getattr(bt,'scheduled_time','') or '',
            # Banking
            getattr(bk,'bank_name',''), getattr(bk,'routing_number',''), getattr(bk,'account_number',''),
            # Flattened collections
            beneficiaries, meds
        ])

    return response


@dashboard_pass_required
def update_submission_status(request, submission_id):
    """Update submission status via AJAX"""
    if request.method == 'POST':
        submission = get_object_or_404(Submission, id=submission_id)
        new_status = request.POST.get('status')
        
        if new_status in dict(Submission._meta.get_field('status').choices):
            submission.status = new_status
            submission.save()
            return JsonResponse({'success': True, 'status': new_status})
        
        return JsonResponse({'success': False, 'error': 'Invalid status'})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@login_required
@permission_required('formsapp.change_submission', raise_exception=True)
def toggle_certification(request, submission_id):
    """Toggle certification status via AJAX"""
    if request.method == 'POST':
        submission = get_object_or_404(Submission, id=submission_id)
        submission.certified = not submission.certified
        if submission.certified:
            from django.utils import timezone
            submission.certification_date = timezone.now()
        else:
            submission.certification_date = None
        submission.save()
        
        return JsonResponse({
            'success': True, 
            'certified': submission.certified,
            'certification_date': submission.certification_date.isoformat() if submission.certification_date else None
        })
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

def api_submission_status(request, submission_id):
    """API endpoint to check submission status"""
    try:
        submission = get_object_or_404(Submission, id=submission_id)
        return JsonResponse({
            'id': str(submission.id),
            'status': submission.status,
            'certified': submission.certified,
            'created_at': submission.created_at.isoformat(),
            'full_name': submission.full_name,
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)