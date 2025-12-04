import csv
import io
from datetime import date, timedelta  # <--- Added for Renewal Logic
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Sum, Q
from django.contrib import messages
from .models import Student, Enrollment, AttendanceRecord, Course
from .forms import StudentForm, CSVUploadForm
from datetime import date, timedelta
# ==========================================
# 1. DASHBOARD VIEW
# ==========================================
def dashboard(request):
    # 1. Total Active Students
    total_students = Student.objects.count()
    
    # 2. Total Revenue (Sum of all fees_paid in Enrollment table)
    revenue_data = Enrollment.objects.aggregate(Sum('fees_paid'))
    total_revenue = revenue_data['fees_paid__sum'] or 0
    
    # 3. Low Attendance Warning (Logic: Find students with < 75% attendance)
    all_attendance = AttendanceRecord.objects.select_related('enrollment__student', 'enrollment__course').all()
    at_risk_list = []
    
    for record in all_attendance:
        if record.attendance_percentage < 75:
            at_risk_list.append(record)
            
    context = {
        'total_students': total_students,
        'total_revenue': total_revenue,
        'at_risk_count': len(at_risk_list),
        'at_risk_list': at_risk_list[:10],
    }
    return render(request, 'dashboard.html', context)


# ==========================================
# 2. STUDENT LIST & SEARCH VIEW
# ==========================================
def student_list(request):
    query = request.GET.get('q')
    students = Student.objects.all().order_by('-joining_date')
    
    if query:
        students = students.filter(
            Q(name__icontains=query) | 
            Q(student_id__icontains=query)
        )
        
    return render(request, 'student_list.html', {'students': students})


# ==========================================
# 3. STUDENT PROFILE DETAIL
# ==========================================
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    enrollments = student.enrollments.select_related('course', 'attendance').all()
    
    return render(request, 'student_detail.html', {
        'student': student, 
        'enrollments': enrollments
    })


# ==========================================
# 4. CRUD OPERATIONS
# ==========================================
def student_create(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            student = form.save()
            messages.success(request, f"Student '{student.name}' created successfully!")
            return redirect('student_list')
    else:
        form = StudentForm()
    return render(request, 'student_form.html', {'form': form, 'title': 'Add New Student'})

def student_update(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Student details updated!")
            return redirect('student_list')
    else:
        form = StudentForm(instance=student)
    return render(request, 'student_form.html', {'form': form, 'title': 'Edit Student'})

def student_delete(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        name = student.name
        student.delete()
        messages.success(request, f"Student '{name}' has been deleted.")
        return redirect('student_list')
    return render(request, 'student_confirm_delete.html', {'student': student})


# ==========================================
# 5. BULK DATA IMPORT (CSV)
# ==========================================
# core/views.py

# ... imports ...

def student_import(request):
    if request.method == "POST":
        form = CSVUploadForm(request.POST, request.FILES)
        if form.is_valid():
            csv_file = request.FILES['csv_file']
            
            if not csv_file.name.endswith('.csv'):
                messages.error(request, 'Please upload a CSV file.')
                return redirect('student_import')

            try:
                data_set = csv_file.read().decode('UTF-8')
                io_string = io.StringIO(data_set)
                next(io_string) # Skip header
                
                count = 0
                for row in csv.reader(io_string, delimiter=',', quotechar='"'):
                    # MAPPING BASED ON YOUR 'FormResponses1.csv':
                    # row[1]: Email
                    # row[2]: Student Name
                    # row[3]: WhatsApp Number
                    # row[5]: Activity (Course Name)
                    # row[7]: Fees Paid Amount
                    # row[10]: Student ID (e.g. KD25GT001)

                    if len(row) >= 8:
                        # 1. Create or Update Student
                        student, created = Student.objects.update_or_create(
                            student_id=row[10].strip() if row[10] else f"TEMP-{count}", # Fallback ID if empty
                            defaults={
                                'name': row[2].strip(),
                                'email': row[1].strip(),
                                'phone': row[3].strip()
                            }
                        )

                        # 2. Handle Course (Get or Create)
                        course_name = row[5].strip()
                        course, _ = Course.objects.get_or_create(
                            name=course_name, 
                            defaults={'category': 'Music'} # Default category
                        )

                        # 3. Create Enrollment (THIS ADDS THE FEES)
                        # We use 'get_or_create' so we don't duplicate fees if you upload twice
                        Enrollment.objects.get_or_create(
                            student=student,
                            course=course,
                            defaults={
                                'fees_paid': float(row[7]) if row[7] else 0, # Grab Fee from Col 7
                                'status': 'Active'
                            }
                        )
                        count += 1
                
                messages.success(request, f"Processed {count} records. Revenue Updated!")
                return redirect('student_list')
                
            except Exception as e:
                messages.error(request, f"Error: {e}")
                return redirect('student_import')
    else:
        form = CSVUploadForm()
        
    return render(request, 'student_import.html', {'form': form})

# ==========================================
# 6. FEES RENEWAL LOGIC (NEW)
# ==========================================
# ==========================================
# 6. FEES RENEWAL LOGIC
# ==========================================
def renewal_list(request):
    today = date.today()
    # Default: Look 30 days into the future
    next_30_days = today + timedelta(days=30)

    # Get date range from URL (if user selected one)
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    # Base Query: Only Active enrollments
    enrollments = Enrollment.objects.filter(status='Active').select_related('student', 'course')

    if start_date and end_date:
        # Filter by specific user dates
        enrollments = enrollments.filter(end_date__range=[start_date, end_date])
    else:
        # Filter by default (next 30 days)
        enrollments = enrollments.filter(end_date__range=[today, next_30_days])

    enrollments = enrollments.order_by('end_date')

    context = {
        'enrollments': enrollments,
        'today': today,
        'start_date': start_date or today.strftime('%Y-%m-%d'),
        'end_date': end_date or next_30_days.strftime('%Y-%m-%d'),
    }
    return render(request, 'renewal_list.html', context)