from __future__ import annotations
import json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'; OUT=ROOT/'outputs'; RES=OUT/'results'; CHARTS=OUT/'charts'
for d in [RES,CHARTS]: d.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'figure.figsize':(10,5.2),'axes.grid':True,'grid.alpha':0.18,'axes.spines.top':False,'axes.spines.right':False,'font.size':10})

def read(n): return pd.read_csv(DATA/f'{n}.csv')
DimDate=read('DimDate'); DimSubject=read('DimSubject'); DimTeacher=read('DimTeacher'); DimClass=read('DimClass'); DimStudent=read('DimStudent')
E=read('FactEnrollment'); A=read('FactAssessment'); Att=read('FactAttendance'); F=read('FactFeePayment')
A['ScorePct']=A['Score']/A['MaxScore']*100
Att['PresentFlag']=Att['PresentFlag'].astype(int); Att['LateFlag']=Att['LateFlag'].astype(int)

summary={
 'students':int(DimStudent['StudentID'].nunique()),
 'enrollments':int(len(E)),
 'avg_score_pct':float(A['ScorePct'].mean()),
 'pass_rate_pct':float((A['ScorePct']>=50).mean()*100),
 'attendance_rate_pct':float(Att['PresentFlag'].mean()*100),
 'fee_due_usd':float(F['AmountDueUsd'].sum()),
 'fee_paid_usd':float(F['AmountPaidUsd'].sum()),
 'fee_balance_usd':float(F['BalanceUsd'].sum()),
 'collection_rate_pct':float(F['AmountPaidUsd'].sum()/F['AmountDueUsd'].sum()*100),
 'dq_issues':int(A['StudentID'].isna().sum() + (A['Score']<0).sum() + (A['Score']>A['MaxScore']).sum() + (~E['StudentID'].isin(DimStudent['StudentID'])).sum() + (~E['ClassID'].isin(DimClass['ClassID'])).sum())
}

steps=[]
def save(df,name,step): path=RES/f'q{step:02d}_{name}.csv'; df.to_csv(path,index=False); steps.append({'step':step,'name':name,'file':str(path.relative_to(ROOT)),'rows':len(df)}); return df

# 1-6 enrollment
term_order=['2024-T1','2024-T2','2024-T3','2025-T1','2025-T2','2025-T3']
cat=lambda s: pd.Categorical(s, categories=term_order, ordered=True)
save(E.groupby('Term',as_index=False).agg(EnrolledStudents=('StudentID','nunique'),EnrollmentRecords=('EnrollmentID','count')).assign(_o=lambda d:cat(d['Term'])).sort_values('_o').drop(columns=['_o']),'enrolment_by_term',1)
first=E.groupby('StudentID',as_index=False)['Term'].min().rename(columns={'Term':'FirstTerm'})
E2=E.merge(first,on='StudentID')
save(E2.assign(New=(E2['Term']==E2['FirstTerm']).astype(int),Returning=(E2['Term']!=E2['FirstTerm']).astype(int)).groupby('Term',as_index=False).agg(NewEnrollments=('New','sum'),ReturningEnrollments=('Returning','sum')).assign(_o=lambda d:cat(d['Term'])).sort_values('_o').drop(columns=['_o']),'new_vs_returning_by_term',2)
save(E.merge(DimStudent[['StudentID','Program']],on='StudentID').groupby(['Program','Term'],as_index=False).agg(Students=('StudentID','nunique')).assign(_o=lambda d:cat(d['Term'])).sort_values(['_o','Students'],ascending=[True,False]).drop(columns=['_o']),'enrolment_by_program_term',3)
save(E.merge(DimSubject,on='SubjectID').groupby(['Department','SubjectName','Term'],as_index=False).agg(Enrollments=('EnrollmentID','count')).assign(_o=lambda d:cat(d['Term'])).sort_values(['_o','Enrollments'],ascending=[True,False]).drop(columns=['_o']),'enrolment_by_subject_term',4)
fill=E.groupby('ClassID',as_index=False).agg(Enrollments=('EnrollmentID','count')).merge(DimClass[['ClassID','Term','Capacity']],on='ClassID')
fill['FillRatePct']=fill['Enrollments']/fill['Capacity']*100
save(fill.groupby('Term',as_index=False).agg(AvgFillRatePct=('FillRatePct','mean')).assign(_o=lambda d:cat(d['Term'])).sort_values('_o').drop(columns=['_o']),'avg_class_fill_rate',5)
save(DimStudent.groupby('EnrollmentStatus',as_index=False).agg(Students=('StudentID','count')).sort_values('Students',ascending=False),'student_status_mix',6)
# 7-12 performance
A_s=A.merge(DimSubject.rename(columns={'Department':'SubjectDepartment'}),on='SubjectID').merge(DimStudent[['StudentID','StudentCode','Program','Gender']],on='StudentID').merge(DimTeacher[['TeacherID','TeacherCode','Department']],on='TeacherID')
save(A_s.groupby('SubjectName',as_index=False).agg(AvgScorePct=('ScorePct','mean'),Assessments=('AssessmentID','count')).sort_values('AvgScorePct',ascending=False),'avg_score_by_subject',7)
save(A_s.groupby('Term',as_index=False).agg(AvgScorePct=('ScorePct','mean')).assign(_o=lambda d:cat(d['Term'])).sort_values('_o').drop(columns=['_o']),'avg_score_by_term',8)
save(A_s.groupby('SubjectName',as_index=False).agg(PassRatePct=('ScorePct',lambda s:(s>=50).mean()*100)).sort_values('PassRatePct',ascending=False),'pass_rate_by_subject',9)
stu_score=A_s.groupby(['StudentCode','Program'],as_index=False).agg(AvgScorePct=('ScorePct','mean'))
save(stu_score.sort_values('AvgScorePct',ascending=False).head(10),'top_10_students',10)
save(stu_score.sort_values('AvgScorePct',ascending=True).head(10),'bottom_10_students',11)
bins=[-1,50,70,85,101]; labels=['<50 Fail','50-69 Pass','70-84 Merit','85+ Distinction']
save(pd.cut(A['ScorePct'],bins=bins,labels=labels).value_counts().rename_axis('ScoreBucket').reset_index(name='Assessments').sort_values('ScoreBucket'),'score_distribution_buckets',12)
# 13-16 attendance
Att_s=Att.merge(DimSubject.rename(columns={'Department':'SubjectDepartment'}),on='SubjectID').merge(DimStudent[['StudentID','StudentCode','Program']],on='StudentID').merge(DimTeacher[['TeacherID','TeacherCode','Department']],on='TeacherID')
save(Att_s.groupby('Term',as_index=False).agg(AttendanceRatePct=('PresentFlag','mean'),LateRatePct=('LateFlag','mean')).assign(AttendanceRatePct=lambda d:d['AttendanceRatePct']*100,LateRatePct=lambda d:d['LateRatePct']*100).assign(_o=lambda d:cat(d['Term'])).sort_values('_o').drop(columns=['_o']),'attendance_rate_by_term',13)
save(Att_s.groupby('SubjectName',as_index=False).agg(AttendanceRatePct=('PresentFlag',lambda s:s.mean()*100)).sort_values('AttendanceRatePct',ascending=True),'attendance_rate_by_subject',14)
save(Att_s.groupby('Program',as_index=False).agg(AttendanceRatePct=('PresentFlag',lambda s:s.mean()*100)).sort_values('AttendanceRatePct',ascending=True),'attendance_rate_by_program',15)
low_att=Att_s.groupby(['StudentCode','Program'],as_index=False).agg(AttendanceRatePct=('PresentFlag',lambda s:s.mean()*100))
save(low_att[low_att['AttendanceRatePct']<75].sort_values('AttendanceRatePct').head(20),'low_attendance_students',16)
# 17-20 fees
F_s=F.merge(DimStudent[['StudentID','StudentCode','Program']],on='StudentID')
save(F_s.groupby('Term',as_index=False).agg(AmountDueUsd=('AmountDueUsd','sum'),AmountPaidUsd=('AmountPaidUsd','sum'),BalanceUsd=('BalanceUsd','sum'),PaidRatePct=('PaymentStatus',lambda s:(s=='Paid').mean()*100)).assign(_o=lambda d:cat(d['Term'])).sort_values('_o').drop(columns=['_o']),'fee_collection_by_term',17)
save(F_s.groupby('Program',as_index=False).agg(OutstandingBalanceUsd=('BalanceUsd','sum'),AmountDueUsd=('AmountDueUsd','sum')).sort_values('OutstandingBalanceUsd',ascending=False),'outstanding_balance_by_program',18)
save(F_s.groupby('PaymentStatus',as_index=False).agg(Records=('FeePaymentID','count'),AmountDueUsd=('AmountDueUsd','sum'),AmountPaidUsd=('AmountPaidUsd','sum')).sort_values('Records',ascending=False),'fee_payment_status_distribution',19)
save(F_s.groupby(['StudentCode','Program'],as_index=False).agg(BalanceUsd=('BalanceUsd','sum')).query('BalanceUsd>0').sort_values('BalanceUsd',ascending=False).head(20),'top_students_outstanding_balance',20)
# 21-24 teacher
teach=A_s.groupby(['TeacherCode','Department'],as_index=False).agg(AvgScorePct=('ScorePct','mean'),PassRatePct=('ScorePct',lambda s:(s>=50).mean()*100),Assessments=('AssessmentID','count'))
save(teach.sort_values('AvgScorePct',ascending=False),'teacher_effectiveness',21)
work=E.merge(DimTeacher[['TeacherID','TeacherCode','Department']],on='TeacherID').groupby(['TeacherCode','Department'],as_index=False).agg(Classes=('ClassID','nunique'),Students=('StudentID','nunique'),Enrollments=('EnrollmentID','count'))
save(work.sort_values('Enrollments',ascending=False),'teacher_workload',22)
save(Att_s.groupby('TeacherCode',as_index=False).agg(AttendanceRatePct=('PresentFlag',lambda s:s.mean()*100)).sort_values('AttendanceRatePct',ascending=False),'teacher_attendance_outcomes',23)
save(A_s.groupby('Department',as_index=False).agg(AvgScorePct=('ScorePct','mean'),PassRatePct=('ScorePct',lambda s:(s>=50).mean()*100)).sort_values('AvgScorePct',ascending=False),'department_performance_summary',24)
# 25-32 advanced
s_att=Att.groupby('StudentID',as_index=False).agg(AttendanceRatePct=('PresentFlag',lambda s:s.mean()*100))
s_score=A.groupby('StudentID',as_index=False).agg(AvgScorePct=('ScorePct','mean'))
corr=s_att.merge(s_score,on='StudentID').merge(DimStudent[['StudentID','StudentCode']],on='StudentID')[['StudentCode','AttendanceRatePct','AvgScorePct']]
save(corr,'attendance_vs_score_by_student',25)
corr2=corr.copy(); corr2['AttendanceBucket']=np.where(corr2['AttendanceRatePct']<75,'<75%',np.where(corr2['AttendanceRatePct']<90,'75-89%','90%+'))
save(corr2.groupby('AttendanceBucket',as_index=False).agg(AvgScorePct=('AvgScorePct','mean'),Students=('StudentCode','count')),'attendance_bucket_vs_score',26)
save(Att_s.groupby('Term',as_index=False).agg(LateArrivals=('LateFlag','sum'),AttendanceRecords=('AttendanceID','count'),LateRatePct=('LateFlag',lambda s:s.mean()*100)).assign(_o=lambda d:cat(d['Term'])).sort_values('_o').drop(columns=['_o']),'late_attendance_by_term',27)
save(A_s.groupby('AssessmentType',as_index=False).agg(AvgScorePct=('ScorePct','mean'),Records=('AssessmentID','count')).sort_values('AvgScorePct',ascending=False),'performance_by_assessment_type',28)
save(A_s.groupby('SubjectName',as_index=False).agg(AvgScorePct=('ScorePct','mean'),PassRatePct=('ScorePct',lambda s:(s>=50).mean()*100)).sort_values('PassRatePct',ascending=True),'subject_difficulty_proxy',29)
save(A_s.groupby('Program',as_index=False).agg(AvgScorePct=('ScorePct','mean'),PassRatePct=('ScorePct',lambda s:(s>=50).mean()*100)).sort_values('AvgScorePct',ascending=False),'program_performance_comparison',30)
save(A_s.groupby('Gender',as_index=False).agg(AvgScorePct=('ScorePct','mean'),Students=('StudentID','nunique')).sort_values('AvgScorePct',ascending=False),'gender_performance_comparison',31)
t_avg=A_s.groupby(['TeacherID','TeacherCode','Department'],as_index=False).agg(TeacherAvg=('ScorePct','mean'))
d_avg=A_s.groupby('Department',as_index=False).agg(DeptAvg=('ScorePct','mean'))
save(t_avg.merge(d_avg,on='Department').assign(VsDeptPct=lambda d:d['TeacherAvg']-d['DeptAvg'])[['TeacherCode','Department','TeacherAvg','DeptAvg','VsDeptPct']].sort_values('VsDeptPct',ascending=False),'teacher_value_add_proxy',32)
# 33 risk
risk=s_att.merge(s_score,on='StudentID').merge(DimStudent[['StudentID','StudentCode','Program']],on='StudentID')
save(risk[(risk['AttendanceRatePct']<75)|(risk['AvgScorePct']<50)][['StudentCode','Program','AttendanceRatePct','AvgScorePct']].sort_values(['AvgScorePct','AttendanceRatePct']).head(30),'students_at_academic_risk',33)
# 34-37 fees advanced
save(F_s.groupby('Term',as_index=False).apply(lambda g: pd.Series({'CollectionRatePct': g['AmountPaidUsd'].sum()/g['AmountDueUsd'].sum()*100})).reset_index().assign(_o=lambda d:cat(d['Term'])).sort_values('_o').drop(columns=['_o']),'fee_collection_rate_trend',34)
save(F_s.groupby('Term',as_index=False).agg(DiscountUsd=('DiscountUsd','sum'),AmountDueUsd=('AmountDueUsd','sum'),AmountPaidUsd=('AmountPaidUsd','sum')).assign(_o=lambda d:cat(d['Term'])).sort_values('_o').drop(columns=['_o']),'discount_impact',35)
save(F_s.assign(UnpaidBalanceUsd=np.where(F_s['PaymentStatus']=='Unpaid',F_s['BalanceUsd'],0),PartialBalanceUsd=np.where(F_s['PaymentStatus']=='Partial',F_s['BalanceUsd'],0)).groupby('Term',as_index=False).agg(UnpaidBalanceUsd=('UnpaidBalanceUsd','sum'),PartialBalanceUsd=('PartialBalanceUsd','sum'),TotalBalanceUsd=('BalanceUsd','sum')).assign(_o=lambda d:cat(d['Term'])).sort_values('_o').drop(columns=['_o']),'unpaid_balance_aging_proxy',36)
bal=F_s.groupby('StudentID',as_index=False).agg(BalanceUsd=('BalanceUsd','sum'))
save(bal.merge(s_att,on='StudentID').merge(DimStudent[['StudentID','StudentCode','Program']],on='StudentID').query('BalanceUsd>0')[['StudentCode','Program','BalanceUsd','AttendanceRatePct']].sort_values('BalanceUsd',ascending=False).head(25),'revenue_at_risk_students',37)
# 38-40
mode_score=A.merge(DimClass[['ClassID','DeliveryMode']],on='ClassID').groupby('DeliveryMode',as_index=False).agg(AvgScorePct=('ScorePct','mean'))
mode_att=Att.merge(DimClass[['ClassID','DeliveryMode']],on='ClassID').groupby('DeliveryMode',as_index=False).agg(AttendanceRatePct=('PresentFlag',lambda s:s.mean()*100))
save(mode_score.merge(mode_att,on='DeliveryMode',how='outer'),'delivery_mode_performance',38)
cap=E.groupby('ClassID',as_index=False).agg(Enrollments=('EnrollmentID','count')).merge(DimClass[['ClassID','SubjectID','Capacity']],on='ClassID').merge(DimSubject[['SubjectID','SubjectName']],on='SubjectID')
cap['FillRatePct']=cap['Enrollments']/cap['Capacity']*100
save(cap.groupby('SubjectName',as_index=False).agg(FillRatePct=('FillRatePct','mean')).sort_values('FillRatePct',ascending=False),'capacity_utilization_by_subject',39)
# retention proxy
terms=E[['StudentID','Term']].drop_duplicates(); tlist=term_order
ret_rows=[]
for i,t in enumerate(tlist[:-1]):
    cur=set(terms[terms['Term']==t]['StudentID']); nxt=set(terms[terms['Term']==tlist[i+1]]['StudentID'])
    ret_rows.append({'Term':t,'Students':len(cur),'ReturnedNextTerm':len(cur&nxt),'RetentionPct':(len(cur&nxt)/len(cur)*100 if cur else 0)})
save(pd.DataFrame(ret_rows),'retention_proxy',40)
# 41-44
class_perf=A_s.groupby(['ClassID'],as_index=False).agg(AvgScorePct=('ScorePct','mean')).merge(DimClass[['ClassID','ClassCode','SubjectID','TeacherID']],on='ClassID').merge(DimSubject[['SubjectID','SubjectName']],on='SubjectID').merge(DimTeacher[['TeacherID','TeacherCode']],on='TeacherID')
save(class_perf[['ClassCode','SubjectName','TeacherCode','AvgScorePct']].sort_values('AvgScorePct',ascending=False).head(10),'best_performing_classes',41)
save(class_perf[['ClassCode','SubjectName','TeacherCode','AvgScorePct']].sort_values('AvgScorePct',ascending=True).head(10),'worst_performing_classes',42)
Att_d=Att.merge(DimDate[['DateKey','Year','Month','MonthName']],on='DateKey')
save(Att_d.groupby(['Year','Month','MonthName'],as_index=False).agg(AttendanceRatePct=('PresentFlag',lambda s:s.mean()*100)).sort_values(['Year','Month']),'monthly_attendance_trend',43)
F_d=F.merge(DimDate[['DateKey','Year','Month','MonthName']],on='DateKey')
save(F_d.groupby(['Year','Month','MonthName'],as_index=False).agg(AmountPaidUsd=('AmountPaidUsd','sum'),BalanceUsd=('BalanceUsd','sum')).sort_values(['Year','Month']),'monthly_fee_collection_trend',44)
# 45-48
save(F.assign(DiscountFlag=np.where(F['DiscountUsd']>0,'Discounted','No discount')).groupby('DiscountFlag',as_index=False).agg(StudentsTerms=('FeePaymentID','count'),DiscountUsd=('DiscountUsd','sum'),AmountPaidUsd=('AmountPaidUsd','sum')),'discount_share',45)
save(pd.DataFrame([{'NullStudentRefs':int(A['StudentID'].isna().sum()),'InvalidScores':int(((A['Score']<0)|(A['Score']>A['MaxScore'])).sum())}]),'dq_null_invalid',46)
save(pd.DataFrame([{'OrphanEnrollmentStudents':int((~E['StudentID'].isin(DimStudent['StudentID'])).sum()),'OrphanEnrollmentClasses':int((~E['ClassID'].isin(DimClass['ClassID'])).sum())}]),'dq_orphan_keys',47)
save(pd.DataFrame([{'Students':summary['students'],'Enrollments':summary['enrollments'],'AvgScorePct':summary['avg_score_pct'],'AttendanceRatePct':summary['attendance_rate_pct'],'FeeDueUsd':summary['fee_due_usd'],'FeePaidUsd':summary['fee_paid_usd'],'FeeBalanceUsd':summary['fee_balance_usd']}]),'kpi_control_totals',48)

# charts
term_df=load1= pd.read_csv(RES/'q01_enrolment_by_term.csv')
fig,ax=plt.subplots(); ax.plot(term_df['Term'],term_df['EnrolledStudents'],marker='o',color='#0d7a6f'); ax.set_title('Enrolment by Term'); ax.tick_params(axis='x',rotation=30); fig.tight_layout(); fig.savefig(CHARTS/'enrolment_trend.png',dpi=170); plt.close(fig)
sc=pd.read_csv(RES/'q07_avg_score_by_subject.csv'); fig,ax=plt.subplots(); ax.barh(sc['SubjectName'],sc['AvgScorePct'],color='#1d4f82'); ax.set_title('Average Score by Subject'); fig.tight_layout(); fig.savefig(CHARTS/'score_by_subject.png',dpi=170); plt.close(fig)
att=pd.read_csv(RES/'q13_attendance_rate_by_term.csv'); fig,ax=plt.subplots(); ax.plot(att['Term'],att['AttendanceRatePct'],marker='o',color='#0d7a6f'); ax.set_title('Attendance Rate by Term'); ax.tick_params(axis='x',rotation=30); fig.tight_layout(); fig.savefig(CHARTS/'attendance_trend.png',dpi=170); plt.close(fig)
fee=pd.read_csv(RES/'q17_fee_collection_by_term.csv'); fig,ax=plt.subplots(); x=np.arange(len(fee)); ax.bar(x-0.2,fee['AmountDueUsd'],width=0.4,label='Due',color='#5b6672'); ax.bar(x+0.2,fee['AmountPaidUsd'],width=0.4,label='Paid',color='#0d7a6f'); ax.set_xticks(x); ax.set_xticklabels(fee['Term'],rotation=30); ax.legend(); ax.set_title('Fee Due vs Paid by Term'); fig.tight_layout(); fig.savefig(CHARTS/'fee_collection.png',dpi=170); plt.close(fig)
teach=pd.read_csv(RES/'q21_teacher_effectiveness.csv').head(10).sort_values('AvgScorePct'); fig,ax=plt.subplots(); ax.barh(teach['TeacherCode'],teach['AvgScorePct'],color='#b26a1f'); ax.set_title('Top Teacher Effectiveness (Avg Score %)'); fig.tight_layout(); fig.savefig(CHARTS/'teacher_effectiveness.png',dpi=170); plt.close(fig)
bucket=pd.read_csv(RES/'q26_attendance_bucket_vs_score.csv'); fig,ax=plt.subplots(); ax.bar(bucket['AttendanceBucket'],bucket['AvgScorePct'],color='#7b3f00'); ax.set_title('Attendance Bucket vs Avg Score'); fig.tight_layout(); fig.savefig(CHARTS/'attendance_vs_score.png',dpi=170); plt.close(fig)

(OUT/'summary.json').write_text(json.dumps({'summary':summary,'results':steps},indent=2),encoding='utf-8')
print('rows_enr',len(E),'results',len(steps))
