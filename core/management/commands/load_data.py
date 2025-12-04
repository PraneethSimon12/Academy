import random
from django.core.management.base import BaseCommand
from core.models import Student, Course, Enrollment, AttendanceRecord
from datetime import date, timedelta

class Command(BaseCommand):
    help = 'Loads dummy data for Academy360 demo'

    def handle(self, *args, **kwargs):
        self.stdout.write("Deleting old data...")
        Enrollment.objects.all().delete()
        Student.objects.all().delete()
        Course.objects.all().delete()

        self.stdout.write("Creating Courses...")
        guitar = Course.objects.create(name="Guitar Level 1", category="Music")
        piano = Course.objects.create(name="Piano Grade 2", category="Music")
        kathak = Course.objects.create(name="Kathak Basics", category="Dance")
        
        student_names = [
            "Adwita Baheti", "Kavin Showri", "Aashi Jain", "Swarnim Upadhyay", 
            "Md Rabbani", "Navya Goel", "Stuti K", "Vihaan Majumdar"
        ]

        self.stdout.write("Creating Students & Enrollments...")
        for i, name in enumerate(student_names):
            # Create Student
            student = Student.objects.create(
                student_id=f"KD25-{100+i}",
                name=name,
                email=f"{name.lower().replace(' ', '.')}@example.com",
                phone=f"98765432{i}"
            )
            
            # Create Enrollment
            course = random.choice([guitar, piano, kathak])
            enrollment = Enrollment.objects.create(
                student=student,
                course=course,
                start_date=date.today() - timedelta(days=random.randint(30, 180)),
                fees_paid=random.choice([5000, 12000, 15000]),
                status='Active'
            )
            
            # Create Attendance (Randomize so some are low for the alert)
            allotted = 24
            attended = random.randint(10, 24) # Random attendance
            if i % 3 == 0: # Force some low attendance for demo
                attended = 5 
                
            AttendanceRecord.objects.create(
                enrollment=enrollment,
                classes_allotted=allotted,
                classes_attended=attended
            )

        self.stdout.write(self.style.SUCCESS('Successfully loaded dummy data!'))