from datetime import timedelta
from decimal import Decimal
from django.contrib.auth.decorators import login_required, permission_required
from django.db.models import Count, Sum, Q
from django.shortcuts import render
from django.utils import timezone
from .models import (Employee, EmployeeAssignment, BandPosition, CareerProposal, ActingAssignment,
                     TrainingPlan, TrainingProgram, EmployeeTraining, EmployeeCertification, TrainingBudgetLine)

@login_required
@permission_required('hr.view_hr_dashboard',raise_exception=True)
def dashboard(request):
    today=timezone.localdate()
    active=Employee.objects.filter(Q(employment_status__status_code__iexact='ACTIVE')|Q(employment_status__isnull=True)).count()
    latest_assignments=EmployeeAssignment.objects.filter(is_primary=True,effective_from__lte=today).filter(Q(effective_to__isnull=True)|Q(effective_to__gte=today))
    bp_rows=list(latest_assignments.values('band_position__display_name','band_position__level_order').annotate(total=Count('employee_id',distinct=True)).order_by('band_position__level_order'))
    track_rows=list(latest_assignments.values('career_track__track_name').annotate(total=Count('employee_id',distinct=True)).order_by('-total')[:6])
    unit_rows=list(latest_assignments.values('organization_version__unit_name').annotate(total=Count('employee_id',distinct=True)).order_by('-total')[:6])
    psa_rows=list(latest_assignments.values('psa__city').annotate(total=Count('employee_id',distinct=True)).order_by('-total')[:6])
    proposals=CareerProposal.objects.exclude(status__in=['CLOSED','REJECTED','IMPLEMENTED']).count()
    pj_active=ActingAssignment.objects.filter(acting_status__in=['ACTIVE','EXTENDED']).count()
    pj_due=ActingAssignment.objects.filter(acting_status__in=['ACTIVE','EXTENDED'],planned_end_date__range=(today,today+timedelta(days=30))).count()
    expiry=EmployeeCertification.objects.filter(status='ACTIVE',expiry_date__gte=today,expiry_date__lte=today+timedelta(days=90)).select_related('employee').order_by('expiry_date')[:8]
    expired=EmployeeCertification.objects.filter(status='ACTIVE',expiry_date__lt=today).count()
    total_hours=EmployeeTraining.objects.aggregate(total=Sum('recognized_hours'))['total'] or Decimal('0')
    programs=TrainingProgram.objects.filter(start_date__year=today.year).count()
    budget=TrainingBudgetLine.objects.aggregate(proposed=Sum('proposed_amount'),approved=Sum('approved_amount'),committed=Sum('committed_amount'),actual=Sum('actual_amount'))
    budget={k:(v or Decimal('0')) for k,v in budget.items()}
    context={'today':today,'active_count':active,'bp_rows':bp_rows,'track_rows':track_rows,'unit_rows':unit_rows,'psa_rows':psa_rows,'proposal_count':proposals,'pj_active':pj_active,'pj_due':pj_due,'expiring':expiry,'expired_count':expired,'total_hours':total_hours,'program_count':programs,'budget':budget,'training_count':EmployeeTraining.objects.count(),'cert_count':EmployeeCertification.objects.count(),'employee_count':Employee.objects.count(),'plan_count':TrainingPlan.objects.count()}
    return render(request,'hr/dashboard.html',context)

@login_required
@permission_required('hr.view_hr_reports',raise_exception=True)
def reports(request):
    today=timezone.localdate()
    training_by_org=list(EmployeeTraining.objects.select_related('employee').values('employee__assignments__organization_version__unit_name').annotate(participants=Count('id'),hours=Sum('recognized_hours')).order_by('-hours')[:20])
    categories=list(EmployeeTraining.objects.values('training_program__category__category_name').annotate(participants=Count('id'),hours=Sum('recognized_hours')).order_by('-participants'))
    cert_status=list(EmployeeCertification.objects.values('status').annotate(total=Count('id')).order_by('status'))
    budget_lines=TrainingBudgetLine.objects.select_related('item','item__plan').order_by('-fiscal_year','item__plan__plan_name')[:30]
    context={'training_by_org':training_by_org,'categories':categories,'cert_status':cert_status,'budget_lines':budget_lines,'today':today}
    return render(request,'hr/reports.html',context)
