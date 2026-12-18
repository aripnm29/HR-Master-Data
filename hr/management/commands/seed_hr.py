from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from hr.models import BandPosition, CareerTrack, ProposalType, TrainingCategory, EmploymentStatus

class Command(BaseCommand):
    help='Menyiapkan master awal BP, Career Track, tipe usulan, kategori training, status, dan role HR.'
    def handle(self,*args,**options):
        for code,name,order in [('BP I','BP I',1),('BP II','BP II',2),('BP III','BP III',3),('BP IV','BP IV',4),('BP V','BP V',5),('BP VI','BP VI',6),('BP VIII','BP VIII',7)]:
            BandPosition.objects.update_or_create(bp_code=code,defaults={'display_name':name,'level_order':order,'is_active':True})
        for code,name in [('MANAGERIAL','Managerial'),('FUNCTIONAL','Functional'),('NON_JOB','Non-Job')]: CareerTrack.objects.update_or_create(track_code=code,defaults={'track_name':name,'is_active':True})
        for code,name in [('PROMOTION','Promosi'),('MUTATION','Mutasi'),('ASSESSMENT','Assessment'),('FIT_PROPER','Fit & Proper')]: ProposalType.objects.update_or_create(type_code=code,defaults={'type_name':name,'is_active':True})
        for code,name in [('TECHNICAL','Technical'),('LEADERSHIP','Leadership'),('SOFT_SKILL','Soft Skill'),('SAFETY','Safety'),('COMPLIANCE','Compliance'),('OTHER','Lainnya')]: TrainingCategory.objects.update_or_create(category_code=code,defaults={'category_name':name,'is_active':True})
        EmploymentStatus.objects.update_or_create(status_code='ACTIVE',defaults={'status_name':'Aktif','is_active':True})
        all_models=['employee','employmentstatus','employmenthistory','organizationalunit','organizationalunitversion','bandposition','careertrack','position','positionbandmapping','positioncareertrackmapping','personnelsubarea','location','grade','employeeassignment','employeepositionhistory','employeebandpositionhistory','employeepsahistory','employeeapplicationaccess','actingassignment','employeeeducation','employeeassessment','employeetalentcluster','competencysummary','proposaltype','employeeaspiration','aspirationdocument','careerproposal','careerproposaldetail','proposaldocument','careerstatushistory','careerimplementation','careercommitteesession','committeeparticipant','committeeagendaitem','committeedecision','hosubmission','hotrackinglog','trainingcategory','trainingplan','trainingplanitem','trainingbudgetline','trainingplandocument','trainingprogram','employeetraining','trainingdocument','certificationtype','employeecertification','certificationdocument']
        for group_name in ['HC Admin','HC Regional','Management Viewer']:
            group,_=Group.objects.get_or_create(name=group_name)
            perms=Permission.objects.filter(content_type__app_label='hr',content_type__model__in=all_models)
            if group_name=='Management Viewer':
                perms=Permission.objects.filter(content_type__app_label='hr',codename__in=['view_hr_dashboard','view_hr_reports'])
            elif group_name=='HC Regional': perms=perms.exclude(codename__startswith='delete_')
            else: perms=perms.filter(codename__in=[f'{action}_{model}' for action in ['add','change','delete','view'] for model in all_models])
            group.permissions.set(perms)
        self.stdout.write(self.style.SUCCESS('Master awal dan role HR berhasil disiapkan.'))
