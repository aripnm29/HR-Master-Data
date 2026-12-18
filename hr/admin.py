from django.contrib import admin
from django.utils import timezone
from . import models as m

admin.site.site_header = 'HR Master Data · TIF'
admin.site.site_title = 'HR Master Data'
admin.site.index_title = 'Administrasi HR'

class AuditAdmin(admin.ModelAdmin):
    readonly_fields=('id','created_at','updated_at','created_by','updated_by')
    def save_model(self, request, obj, form, change):
        if not change and hasattr(obj,'created_by_id'): obj.created_by=request.user
        if hasattr(obj,'updated_by_id'): obj.updated_by=request.user
        obj.full_clean()
        super().save_model(request,obj,form,change)

class EmployeeAdmin(AuditAdmin):
    list_display=('nik','full_name','employment_status','hire_date','email','phone')
    search_fields=('nik','full_name','email','phone'); list_filter=('employment_status','gender'); ordering=('full_name',)
class AssignmentAdmin(AuditAdmin):
    list_display=('employee','position','band_position','organization_version','career_track','psa','effective_from','effective_to','is_primary')
    list_filter=('is_primary','band_position','career_track','psa'); search_fields=('employee__nik','employee__full_name','position__position_name')
class TrainingPlanAdmin(AuditAdmin):
    list_display=('plan_code','plan_name','fiscal_year','organizational_unit','priority','status','estimated_participants')
    list_filter=('fiscal_year','status','priority','organizational_unit'); search_fields=('plan_code','plan_name')
class TrainingProgramAdmin(AuditAdmin):
    list_display=('program_code','program_name','category','provider_name','start_date','duration_hours','status')
    list_filter=('category','delivery_type','method','status'); search_fields=('program_code','program_name','provider_name')
class TrainingBudgetAdmin(AuditAdmin):
    list_display=('item','fiscal_year','cost_center_code','cost_component','proposed_amount','approved_amount','committed_amount','actual_amount','remaining')
    list_filter=('fiscal_year','funding_source'); search_fields=('item__program_name','cost_center_code','cost_component')
class CertificationAdmin(AuditAdmin):
    list_display=('employee','certification_name','issuing_body','certificate_number','issue_date','expiry_date','status','effective_status')
    list_filter=('status','certification_type'); search_fields=('employee__nik','employee__full_name','certification_name','certificate_number','issuing_body')

for model in [m.EmploymentStatus,m.EmploymentHistory,m.OrganizationalUnit,m.OrganizationalUnitVersion,m.BandPosition,m.CareerTrack,m.Position,m.PositionBandMapping,m.PositionCareerTrackMapping,m.PersonnelSubArea,m.Location,m.Grade,m.ActingAssignment,m.EmployeeEducation,m.EmployeeAssessment,m.EmployeeTalentCluster,m.CompetencySummary,m.EmployeePositionHistory,m.EmployeeBandPositionHistory,m.EmployeePSAHistory,m.EmployeeApplicationAccess,m.ProposalType,m.EmployeeAspiration,m.AspirationDocument,m.CareerProposal,m.CareerProposalDetail,m.ProposalDocument,m.CareerStatusHistory,m.CareerImplementation,m.CareerCommitteeSession,m.CommitteeParticipant,m.CommitteeAgendaItem,m.CommitteeDecision,m.HOSubmission,m.HOTrackingLog,m.TrainingCategory,m.TrainingPlanItem,m.TrainingPlanDocument,m.TrainingDocument,m.CertificationType,m.CertificationDocument]:
    admin.site.register(model, AuditAdmin)
admin.site.register(m.Employee,EmployeeAdmin)
admin.site.register(m.EmployeeAssignment,AssignmentAdmin)
admin.site.register(m.TrainingPlan,TrainingPlanAdmin)
admin.site.register(m.TrainingProgram,TrainingProgramAdmin)
admin.site.register(m.TrainingBudgetLine,TrainingBudgetAdmin)
admin.site.register(m.EmployeeTraining,AuditAdmin)
admin.site.register(m.EmployeeCertification,CertificationAdmin)
