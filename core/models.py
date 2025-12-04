from django.db import models
from django.db.models import Sum

class Course(models.Model):
    CATEGORY_CHOICES = [
        ('Music', 'Music'),
        ('Dance', 'Dance'),
        ('Art', 'Art'),
    ]
    name = models.CharField(max_length=100)  # e.g. "Guitar Level 1"
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)

    def __str__(self):
        return f"{self.name} ({self.category})"

class Student(models.Model):
    student_id = models.CharField(max_length=50, unique=True, help_text="e.g. KD25GT001")
    name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20)
    joining_date = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.name

class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    fees_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fees_remaining = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Status can be calculated, but storing it is faster for dashboards
    status = models.CharField(max_length=20, default='Active', choices=[('Active', 'Active'), ('Expired', 'Expired')])

    def __str__(self):
        return f"{self.student.name} - {self.course.name}"

class AttendanceRecord(models.Model):
    enrollment = models.OneToOneField(Enrollment, on_delete=models.CASCADE, related_name='attendance')
    classes_allotted = models.IntegerField(default=0)
    classes_attended = models.IntegerField(default=0)

    @property
    def attendance_percentage(self):
        if self.classes_allotted == 0:
            return 0
        return round((self.classes_attended / self.classes_allotted) * 100, 2)

    def __str__(self):
        return f"{self.enrollment.student.name}: {self.attendance_percentage}%"