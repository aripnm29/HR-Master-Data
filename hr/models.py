import uuid
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.utils import timezone


class AuditModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='%(class)s_created')
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name='%(class)s_updated')
    class Meta: abstract = True


class ActiveMaster(AuditModel):
    is_active = models.BooleanField(default=True)
    class Meta: abstract = True
    def __str__(self): return getattr(self, 'name', getattr(self, 'display_name', str(self.pk)))

class EmploymentStatus(ActiveMaster):
    status_code = models.CharField(max_length=30, unique=True)
    status_name = models.CharField(max_length=100)
    def __str__(self): return self.status_name

class Employee(AuditModel):
    GENDER = [('M','Laki-laki'),('F','Perempuan'),('U','Tidak disebutkan')]
    nik = models.CharField('NIK', max_length=40, unique=True)
    full_name = models.CharField('Nama lengkap', max_length=180, db_index=True)
    birth_date = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=1, choices=GENDER, default='U')
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=40, blank=True)
    employment_status = models.ForeignKey(EmploymentStatus, null=True, blank=True, on_delete=models.PROTECT)
    hire_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    class Meta:
        ordering=['full_name']
        permissions=[('view_hr_dashboard','Can view HR dashboard'),('view_hr_reports','Can view HR reports')]
    def __str__(self): return f'{self.nik} · {self.full_name}'

class OrganizationalUnit(ActiveMaster):
    unit_code = models.CharField(max_length=40, unique=True)
    name = models.CharField(max_length=180)
    unit_type = models.CharField(max_length=80, blank=True)
    def __str__(self): return f'{self.unit_code} · {self.name}'

class OrganizationalUnitVersion(AuditModel):
    unit = models.ForeignKey(OrganizationalUnit, on_delete=models.PROTECT, related_name='versions')
    unit_name = models.CharField(max_length=180)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.PROTECT, related_name='children')
    unit_type = models.CharField(max_length=80, blank=True)
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)
    class Meta: ordering=['unit_name','-effective_from']; constraints=[models.CheckConstraint(condition=Q(effective_to__isnull=True)|Q(effective_to__gte=models.F('effective_from')), name='unit_version_valid_dates')]
    def __str__(self): return f'{self.unit_name} ({self.effective_from})'

class BandPosition(ActiveMaster):
    bp_code = models.CharField(max_length=20, unique=True)
    display_name = models.CharField(max_length=80)
    level_order = models.PositiveSmallIntegerField(unique=True)
    class Meta: ordering=['level_order']
    def __str__(self): return self.display_name

class CareerTrack(ActiveMaster):
    track_code = models.CharField(max_length=30, unique=True)
    track_name = models.CharField(max_length=100)
    def __str__(self): return self.track_name

class Position(ActiveMaster):
    position_code = models.CharField(max_length=40, unique=True)
    position_name = models.CharField(max_length=180)
    position_category = models.CharField(max_length=80, blank=True)
    band_positions = models.ManyToManyField(BandPosition, through='PositionBandMapping', related_name='positions')
    career_tracks = models.ManyToManyField(CareerTrack, through='PositionCareerTrackMapping', related_name='positions')
    def __str__(self): return self.position_name

class PositionBandMapping(AuditModel):
    position = models.ForeignKey(Position, on_delete=models.PROTECT)
    band_position = models.ForeignKey(BandPosition, on_delete=models.PROTECT)
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['position','effective_from'], name='position_bp_start_unique')]

class PositionCareerTrackMapping(AuditModel):
    position = models.ForeignKey(Position, on_delete=models.PROTECT)
    career_track = models.ForeignKey(CareerTrack, on_delete=models.PROTECT)
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)

class PersonnelSubArea(ActiveMaster):
    psa_code = models.CharField(max_length=30, unique=True)
    psa_name = models.CharField(max_length=120)
    city = models.CharField(max_length=120)
    province = models.CharField(max_length=120, blank=True)
    def __str__(self): return f'{self.psa_name} · {self.city}'

class Location(ActiveMaster):
    location_code = models.CharField(max_length=30, unique=True)
    location_name = models.CharField(max_length=140)
    address = models.TextField(blank=True)

class Grade(ActiveMaster):
    grade_code = models.CharField(max_length=30, unique=True)
    grade_name = models.CharField(max_length=100)
    def __str__(self): return self.grade_name

class EmployeeAssignment(AuditModel):
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT, related_name='assignments')
    organization_version = models.ForeignKey(OrganizationalUnitVersion, null=True, blank=True, on_delete=models.PROTECT)
    position = models.ForeignKey(Position, null=True, blank=True, on_delete=models.PROTECT)
    band_position = models.ForeignKey(BandPosition, null=True, blank=True, on_delete=models.PROTECT)
    career_track = models.ForeignKey(CareerTrack, null=True, blank=True, on_delete=models.PROTECT)
    grade = models.ForeignKey(Grade, null=True, blank=True, on_delete=models.PROTECT)
    psa = models.ForeignKey(PersonnelSubArea, null=True, blank=True, on_delete=models.PROTECT)
    location = models.ForeignKey(Location, null=True, blank=True, on_delete=models.PROTECT)
    supervisor_assignment = models.ForeignKey('self', null=True, blank=True, on_delete=models.PROTECT, related_name='direct_reports')
    effective_from = models.DateField()
    effective_to = models.DateField(null=True, blank=True)
    is_primary = models.BooleanField(default=True)
    class Meta: ordering=['employee__full_name','-effective_from']; indexes=[models.Index(fields=['employee','effective_from','effective_to'])]; constraints=[models.CheckConstraint(condition=Q(effective_to__isnull=True)|Q(effective_to__gte=models.F('effective_from')), name='assignment_valid_dates')]
    def clean(self):
        super().clean()
        if self.supervisor_assignment_id and self.supervisor_assignment.employee_id==self.employee_id:
            raise ValidationError('Karyawan tidak dapat menjadi atasan untuk assignment dirinya sendiri.')
        if self.effective_to and self.effective_to < self.effective_from: raise ValidationError('Tanggal akhir harus setelah tanggal mulai.')
        if self.is_primary:
            qs=EmployeeAssignment.objects.filter(employee=self.employee,is_primary=True).exclude(pk=self.pk)
            if self.effective_to: qs=qs.filter(effective_from__lte=self.effective_to)
            if self.effective_from: qs=qs.filter(Q(effective_to__isnull=True)|Q(effective_to__gte=self.effective_from))
            if qs.exists(): raise ValidationError('Periode primary assignment karyawan ini bertumpang tindih.')
    def __str__(self): return f'{self.employee} · {self.position or "Assignment"} sejak {self.effective_from}'

class EmployeePositionHistory(AuditModel):
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='position_history'); position=models.ForeignKey(Position,on_delete=models.PROTECT); effective_from=models.DateField(); effective_to=models.DateField(null=True,blank=True); source_assignment=models.ForeignKey(EmployeeAssignment,on_delete=models.PROTECT)
    class Meta: ordering=['employee','-effective_from']

class EmployeeBandPositionHistory(AuditModel):
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='band_history'); band_position=models.ForeignKey(BandPosition,on_delete=models.PROTECT); effective_from=models.DateField(); effective_to=models.DateField(null=True,blank=True); source_assignment=models.ForeignKey(EmployeeAssignment,on_delete=models.PROTECT)
    class Meta: ordering=['employee','-effective_from']

class EmployeePSAHistory(AuditModel):
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='psa_history'); psa=models.ForeignKey(PersonnelSubArea,on_delete=models.PROTECT); effective_from=models.DateField(); effective_to=models.DateField(null=True,blank=True); source_assignment=models.ForeignKey(EmployeeAssignment,on_delete=models.PROTECT)
    class Meta: ordering=['employee','-effective_from']

class EmploymentHistory(AuditModel):
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='employment_history'); employment_status=models.ForeignKey(EmploymentStatus,on_delete=models.PROTECT); effective_from=models.DateField(); effective_to=models.DateField(null=True,blank=True); reference_number=models.CharField(max_length=100,blank=True); notes=models.TextField(blank=True)

class EmployeeApplicationAccess(AuditModel):
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='application_access'); application_name=models.CharField(max_length=140); access_role=models.CharField(max_length=100,blank=True); granted_at=models.DateField(null=True,blank=True); revoked_at=models.DateField(null=True,blank=True); status=models.CharField(max_length=30,default='ACTIVE'); reference_number=models.CharField(max_length=120,blank=True); notes=models.TextField(blank=True)

class ActingAssignment(AuditModel):
    STATUS=[(x,x.replace('_',' ').title()) for x in ['ACTIVE','EXTENDED','WITHDRAWN','COMPLETED','CANCELLED']]
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='acting_assignments')
    acting_position=models.ForeignKey(Position,null=True,blank=True,on_delete=models.PROTECT)
    acting_band_position=models.ForeignKey(BandPosition,null=True,blank=True,on_delete=models.PROTECT)
    start_date=models.DateField(); planned_end_date=models.DateField(null=True,blank=True); actual_end_date=models.DateField(null=True,blank=True)
    acting_status=models.CharField(max_length=20,choices=STATUS,default='ACTIVE')
    appointment_reference=models.CharField(max_length=180,blank=True); withdrawal_reference=models.CharField(max_length=180,blank=True)
    evaluation_result=models.CharField(max_length=120,blank=True); notes=models.TextField(blank=True)
    def __str__(self): return f'PJ · {self.employee} · {self.acting_status}'

class EmployeeEducation(AuditModel):
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='education')
    education_level=models.CharField(max_length=80); institution=models.CharField(max_length=180); major=models.CharField(max_length=140,blank=True)
    graduation_year=models.PositiveSmallIntegerField(null=True,blank=True); is_highest=models.BooleanField(default=False); document_reference=models.CharField(max_length=255,blank=True)
    def __str__(self): return f'{self.employee} · {self.education_level}'

class EmployeeAssessment(AuditModel):
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='assessments')
    assessment_type=models.CharField(max_length=100); assessment_date=models.DateField(); result=models.CharField(max_length=180,blank=True)
    validity_start=models.DateField(null=True,blank=True); validity_end=models.DateField(null=True,blank=True); is_current=models.BooleanField(default=False); notes=models.TextField(blank=True)
    def __str__(self): return f'{self.employee} · {self.assessment_type}'

class EmployeeTalentCluster(AuditModel):
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='talent_clusters'); cluster_year=models.PositiveSmallIntegerField(); cluster_code=models.CharField(max_length=60); assessment_reference=models.CharField(max_length=180,blank=True); notes=models.TextField(blank=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['employee','cluster_year'],name='employee_talent_year_unique')]
    def __str__(self): return f'{self.employee} · {self.cluster_year} · {self.cluster_code}'

class CompetencySummary(AuditModel):
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='competency_summaries'); period=models.CharField(max_length=30)
    k1_score=models.DecimalField(max_digits=6,decimal_places=2,null=True,blank=True); k2_score=models.DecimalField(max_digits=6,decimal_places=2,null=True,blank=True); k3_score=models.DecimalField(max_digits=6,decimal_places=2,null=True,blank=True); k4_score=models.DecimalField(max_digits=6,decimal_places=2,null=True,blank=True); k5_score=models.DecimalField(max_digits=6,decimal_places=2,null=True,blank=True)

class ProposalType(ActiveMaster):
    type_code=models.CharField(max_length=30,unique=True); type_name=models.CharField(max_length=100); description=models.TextField(blank=True)
    def __str__(self): return self.type_name

class EmployeeAspiration(AuditModel):
    STATUS=[(x,x.replace('_',' ').title()) for x in ['UNDER_REVIEW','NEED_CLARIFICATION','ACKNOWLEDGED','CONVERTED_TO_PROPOSAL','ON_HOLD','CLOSED']]
    aspiration_number=models.CharField(max_length=40,unique=True); employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='aspirations'); aspiration_category=models.CharField(max_length=80); aspiration_date=models.DateField(); received_date=models.DateField(null=True,blank=True); communication_channel=models.CharField(max_length=50,blank=True); aspiration_description=models.TextField(); career_interest=models.CharField(max_length=180,blank=True); preferred_org_unit=models.ForeignKey(OrganizationalUnit,null=True,blank=True,on_delete=models.PROTECT); preferred_position=models.ForeignKey(Position,null=True,blank=True,on_delete=models.PROTECT); preferred_location=models.ForeignKey(PersonnelSubArea,null=True,blank=True,on_delete=models.PROTECT); hc_review_notes=models.TextField(blank=True); status=models.CharField(max_length=30,choices=STATUS,default='UNDER_REVIEW')
    def __str__(self): return self.aspiration_number

class CareerProposal(AuditModel):
    STATUS=[(x,x.replace('_',' ').title()) for x in ['DRAFT','SUBMITTED','UNDER_REVIEW','IN_COMMITTEE','RECOMMENDED','SUBMITTED_TO_HO','APPROVED','REJECTED','ON_HOLD','IMPLEMENTED','CLOSED']]
    proposal_number=models.CharField(max_length=40,unique=True); employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='career_proposals'); proposal_type=models.ForeignKey(ProposalType,on_delete=models.PROTECT); source_aspiration=models.ForeignKey(EmployeeAspiration,null=True,blank=True,on_delete=models.PROTECT); proposal_reason=models.TextField(blank=True); priority=models.CharField(max_length=20,blank=True); proposal_date=models.DateField(); status=models.CharField(max_length=30,choices=STATUS,default='DRAFT'); proposed_assignment_target=models.JSONField(default=dict,blank=True); current_assignment_snapshot=models.JSONField(default=dict,blank=True)
    def __str__(self): return self.proposal_number

class CareerProposalDetail(AuditModel):
    proposal=models.ForeignKey(CareerProposal,on_delete=models.PROTECT,related_name='details'); assessment_type=models.CharField(max_length=100,blank=True); target_position=models.ForeignKey(Position,null=True,blank=True,on_delete=models.PROTECT); target_grade=models.ForeignKey(Grade,null=True,blank=True,on_delete=models.PROTECT); notes=models.TextField(blank=True)

class ProposalDocument(AuditModel):
    proposal=models.ForeignKey(CareerProposal,on_delete=models.PROTECT,related_name='documents'); document_type=models.CharField(max_length=80); file_name=models.CharField(max_length=180); file_path=models.CharField(max_length=255); uploaded_at=models.DateTimeField(auto_now_add=True)

class AspirationDocument(AuditModel):
    aspiration=models.ForeignKey(EmployeeAspiration,on_delete=models.PROTECT,related_name='documents'); document_type=models.CharField(max_length=80); file_name=models.CharField(max_length=180); file_path=models.CharField(max_length=255); uploaded_at=models.DateTimeField(auto_now_add=True)

class CareerStatusHistory(AuditModel):
    proposal=models.ForeignKey(CareerProposal,on_delete=models.PROTECT,related_name='status_history'); previous_status=models.CharField(max_length=30,blank=True); new_status=models.CharField(max_length=30); change_notes=models.TextField(blank=True); changed_at=models.DateTimeField(default=timezone.now)

class CareerImplementation(AuditModel):
    STATUS=[('NOT_STARTED','Belum dimulai'),('IN_PROGRESS','Berjalan'),('COMPLETED','Selesai'),('CANCELLED','Dibatalkan')]
    proposal=models.ForeignKey(CareerProposal,on_delete=models.PROTECT,related_name='implementations'); implementation_status=models.CharField(max_length=20,choices=STATUS,default='NOT_STARTED'); effective_date=models.DateField(null=True,blank=True); implementation_date=models.DateField(null=True,blank=True); reference_number=models.CharField(max_length=100,blank=True); document_path=models.CharField(max_length=255,blank=True); notes=models.TextField(blank=True)

class CareerCommitteeSession(AuditModel):
    STATUS=[('DRAFT','Draft'),('SCHEDULED','Terjadwal'),('IN_PROGRESS','Berlangsung'),('COMPLETED','Selesai'),('CANCELLED','Dibatalkan')]
    committee_number=models.CharField(max_length=40,unique=True); committee_name=models.CharField(max_length=140); regional_org_unit=models.ForeignKey(OrganizationalUnitVersion,null=True,blank=True,on_delete=models.PROTECT); meeting_date=models.DateField(); meeting_type=models.CharField(max_length=80,blank=True); meeting_location=models.CharField(max_length=140,blank=True); notes=models.TextField(blank=True); status=models.CharField(max_length=20,choices=STATUS,default='DRAFT')
    def __str__(self): return self.committee_number

class CommitteeParticipant(AuditModel):
    session=models.ForeignKey(CareerCommitteeSession,on_delete=models.PROTECT,related_name='participants'); employee=models.ForeignKey(Employee,null=True,blank=True,on_delete=models.PROTECT); participant_name=models.CharField(max_length=140); participant_role=models.CharField(max_length=80,blank=True); attendance_status=models.CharField(max_length=40,blank=True)

class CommitteeAgendaItem(AuditModel):
    session=models.ForeignKey(CareerCommitteeSession,on_delete=models.PROTECT,related_name='agenda_items'); proposal=models.ForeignKey(CareerProposal,on_delete=models.PROTECT,related_name='committee_agenda_items'); agenda_number=models.PositiveSmallIntegerField(); discussion_notes=models.TextField(blank=True); decision_status=models.CharField(max_length=50,blank=True)
    class Meta: unique_together=[('session','agenda_number')]

class CommitteeDecision(AuditModel):
    agenda_item=models.ForeignKey(CommitteeAgendaItem,on_delete=models.PROTECT,related_name='decisions'); decision=models.CharField(max_length=40); decision_date=models.DateField(); decision_notes=models.TextField(blank=True); document_path=models.CharField(max_length=255,blank=True)

class HOSubmission(AuditModel):
    STATUS=[(x,x.replace('_',' ').title()) for x in ['SUBMITTED_TO_HO','UNDER_REVIEW','NEED_REVISION','PENDING_DECISION','APPROVED','REJECTED','IMPLEMENTED','CLOSED']]
    submission_number=models.CharField(max_length=40,unique=True); proposal=models.ForeignKey(CareerProposal,on_delete=models.PROTECT,related_name='ho_submissions'); submission_date=models.DateField(); submitted_to=models.CharField(max_length=140,blank=True); ho_reference_number=models.CharField(max_length=100,blank=True); ho_pic=models.CharField(max_length=140,blank=True); current_status=models.CharField(max_length=30,choices=STATUS,default='SUBMITTED_TO_HO'); decision_date=models.DateField(null=True,blank=True); decision_notes=models.TextField(blank=True); decision_document_path=models.CharField(max_length=255,blank=True)
    def __str__(self): return self.submission_number

class HOTrackingLog(AuditModel):
    submission=models.ForeignKey(HOSubmission,on_delete=models.PROTECT,related_name='tracking_logs'); activity_date=models.DateField(); activity_type=models.CharField(max_length=80); activity_notes=models.TextField(blank=True); status_after_activity=models.CharField(max_length=30,blank=True); next_follow_up_date=models.DateField(null=True,blank=True); document_path=models.CharField(max_length=255,blank=True)

class TrainingCategory(ActiveMaster):
    category_code=models.CharField(max_length=30,unique=True); category_name=models.CharField(max_length=100); description=models.TextField(blank=True)
    def __str__(self): return self.category_name

class TrainingPlan(AuditModel):
    STATUS=[(x,x.title()) for x in ['DRAFT','SUBMITTED','REVIEWED','APPROVED','REJECTED','DEFERRED','CANCELLED','COMPLETED']]
    PRIORITY=[('HIGH','High'),('MEDIUM','Medium'),('LOW','Low')]
    plan_code=models.CharField(max_length=40,unique=True); fiscal_year=models.PositiveSmallIntegerField(); organizational_unit=models.ForeignKey(OrganizationalUnit,on_delete=models.PROTECT); plan_name=models.CharField(max_length=180); objective=models.TextField(blank=True); need_source=models.CharField(max_length=80,blank=True); priority=models.CharField(max_length=10,choices=PRIORITY,default='MEDIUM'); target_group=models.TextField(blank=True); estimated_participants=models.PositiveIntegerField(default=0); planned_start_date=models.DateField(null=True,blank=True); planned_end_date=models.DateField(null=True,blank=True); status=models.CharField(max_length=20,choices=STATUS,default='DRAFT'); approved_at=models.DateTimeField(null=True,blank=True); approval_notes=models.TextField(blank=True)
    class Meta: ordering=['-fiscal_year','plan_name']
    def __str__(self): return f'{self.plan_code} · {self.plan_name}'
    def clean(self):
        if self.planned_start_date and self.planned_end_date and self.planned_end_date<self.planned_start_date: raise ValidationError('Tanggal akhir rencana harus setelah tanggal mulai.')

class TrainingProgram(AuditModel):
    DELIVERY=[('INTERNAL','Internal'),('EXTERNAL','Eksternal')]; METHOD=[('OFFLINE','Offline'),('ONLINE','Online'),('HYBRID','Hybrid')]
    STATUS=[('PLANNED','Direncanakan'),('OPEN','Dibuka'),('IN_PROGRESS','Berlangsung'),('COMPLETED','Selesai'),('CANCELLED','Dibatalkan')]
    program_code=models.CharField(max_length=40,unique=True); program_name=models.CharField(max_length=180); category=models.ForeignKey(TrainingCategory,null=True,blank=True,on_delete=models.PROTECT); provider_name=models.CharField(max_length=180,blank=True); delivery_type=models.CharField(max_length=12,choices=DELIVERY,default='INTERNAL'); method=models.CharField(max_length=12,choices=METHOD,default='OFFLINE'); start_date=models.DateField(null=True,blank=True); end_date=models.DateField(null=True,blank=True); duration_hours=models.DecimalField(max_digits=7,decimal_places=2,default=0); location=models.CharField(max_length=180,blank=True); description=models.TextField(blank=True); status=models.CharField(max_length=15,choices=STATUS,default='PLANNED'); plan_item=models.ForeignKey('TrainingPlanItem',null=True,blank=True,on_delete=models.PROTECT,related_name='programs')
    def __str__(self): return f'{self.program_code} · {self.program_name}'
    def clean(self):
        if self.duration_hours is not None and self.duration_hours < 0: raise ValidationError('Durasi tidak boleh negatif.')
        if self.start_date and self.end_date and self.end_date<self.start_date: raise ValidationError('Tanggal akhir harus setelah tanggal mulai.')

class TrainingPlanItem(AuditModel):
    plan=models.ForeignKey(TrainingPlan,on_delete=models.PROTECT,related_name='items'); category=models.ForeignKey(TrainingCategory,null=True,blank=True,on_delete=models.PROTECT); program_name=models.CharField(max_length=180); target_competency=models.CharField(max_length=180,blank=True); target_participants=models.PositiveIntegerField(default=0); duration_hours=models.DecimalField(max_digits=7,decimal_places=2,default=0); delivery_method=models.CharField(max_length=12,choices=TrainingProgram.METHOD,default='OFFLINE'); planned_provider=models.CharField(max_length=180,blank=True); planned_start_date=models.DateField(null=True,blank=True); planned_end_date=models.DateField(null=True,blank=True); estimated_cost=models.DecimalField(max_digits=16,decimal_places=2,default=0)
    def __str__(self): return self.program_name

class TrainingBudgetLine(AuditModel):
    item=models.ForeignKey(TrainingPlanItem,on_delete=models.PROTECT,related_name='budget_lines'); fiscal_year=models.PositiveSmallIntegerField(); cost_center_code=models.CharField(max_length=50,blank=True); funding_source=models.CharField(max_length=100,blank=True); cost_component=models.CharField(max_length=100); proposed_amount=models.DecimalField(max_digits=16,decimal_places=2,default=0); approved_amount=models.DecimalField(max_digits=16,decimal_places=2,default=0); committed_amount=models.DecimalField(max_digits=16,decimal_places=2,default=0); actual_amount=models.DecimalField(max_digits=16,decimal_places=2,default=0); notes=models.TextField(blank=True)
    def clean(self):
        for field in ['proposed_amount','approved_amount','committed_amount','actual_amount']:
            if getattr(self,field)<0: raise ValidationError(f'{field} tidak boleh negatif.')
    @property
    def remaining(self): return self.approved_amount-self.actual_amount

class TrainingPlanDocument(AuditModel):
    plan=models.ForeignKey(TrainingPlan,on_delete=models.PROTECT,related_name='documents'); plan_item=models.ForeignKey(TrainingPlanItem,null=True,blank=True,on_delete=models.PROTECT,related_name='documents'); document_type=models.CharField(max_length=80); file_name=models.CharField(max_length=180); file_path=models.CharField(max_length=255); uploaded_at=models.DateTimeField(auto_now_add=True)

class EmployeeTraining(AuditModel):
    PARTICIPATION=[(x,x.replace('_',' ').title()) for x in ['REGISTERED','ATTENDED','COMPLETED','CANCELLED','NO_SHOW']]; RESULTS=[('PENDING','Belum dinilai'),('PASSED','Lulus'),('FAILED','Tidak lulus'),('NOT_APPLICABLE','Tidak berlaku')]
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='trainings'); training_program=models.ForeignKey(TrainingProgram,on_delete=models.PROTECT,related_name='participants'); participation_status=models.CharField(max_length=16,choices=PARTICIPATION,default='REGISTERED'); result=models.CharField(max_length=16,choices=RESULTS,default='PENDING'); recognized_hours=models.DecimalField(max_digits=7,decimal_places=2,default=0); completion_date=models.DateField(null=True,blank=True); notes=models.TextField(blank=True); batch_reference=models.CharField(max_length=60,blank=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['employee','training_program','batch_reference'],name='employee_program_batch_unique')]
    def clean(self):
        if self.recognized_hours<0: raise ValidationError('Jam pelatihan tidak boleh negatif.')
    def __str__(self): return f'{self.employee} · {self.training_program}'

class CertificationType(ActiveMaster):
    type_code=models.CharField(max_length=30,unique=True); type_name=models.CharField(max_length=100); category=models.CharField(max_length=80); issuing_body=models.CharField(max_length=180,blank=True)
    def __str__(self): return self.type_name

class EmployeeCertification(AuditModel):
    STATUS=[('ACTIVE','Aktif'),('EXPIRED','Kedaluwarsa'),('SUSPENDED','Ditangguhkan'),('REVOKED','Dicabut'),('PENDING_VERIFICATION','Menunggu verifikasi')]
    employee=models.ForeignKey(Employee,on_delete=models.PROTECT,related_name='certifications'); certification_type=models.ForeignKey(CertificationType,null=True,blank=True,on_delete=models.PROTECT); certification_name=models.CharField(max_length=180); issuing_body=models.CharField(max_length=180); certificate_number=models.CharField(max_length=100,blank=True); issue_date=models.DateField(null=True,blank=True); expiry_date=models.DateField(null=True,blank=True); status=models.CharField(max_length=22,choices=STATUS,default='PENDING_VERIFICATION'); training_program=models.ForeignKey(TrainingProgram,null=True,blank=True,on_delete=models.PROTECT); notes=models.TextField(blank=True); verified_at=models.DateTimeField(null=True,blank=True)
    class Meta: constraints=[models.UniqueConstraint(fields=['issuing_body','certificate_number'],condition=~Q(certificate_number=''),name='certificate_issuer_number_unique')]
    @property
    def effective_status(self):
        if self.status=='ACTIVE' and self.expiry_date and self.expiry_date<timezone.localdate(): return 'EXPIRED'
        return self.get_status_display()
    def __str__(self): return f'{self.employee} · {self.certification_name}'

class TrainingDocument(AuditModel):
    training_program=models.ForeignKey(TrainingProgram,null=True,blank=True,on_delete=models.PROTECT,related_name='documents'); employee_training=models.ForeignKey(EmployeeTraining,null=True,blank=True,on_delete=models.PROTECT,related_name='documents'); document_type=models.CharField(max_length=80); file_name=models.CharField(max_length=180); file_path=models.CharField(max_length=255); uploaded_at=models.DateTimeField(auto_now_add=True)
    def clean(self):
        if bool(self.training_program_id)==bool(self.employee_training_id): raise ValidationError('Pilih tepat satu: dokumen program atau dokumen peserta.')

class CertificationDocument(AuditModel):
    certification=models.ForeignKey(EmployeeCertification,on_delete=models.PROTECT,related_name='documents'); document_type=models.CharField(max_length=80); file_name=models.CharField(max_length=180); file_path=models.CharField(max_length=255); uploaded_at=models.DateTimeField(auto_now_add=True)
