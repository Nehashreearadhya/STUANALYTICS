import os
import django
import random
from datetime import datetime, timedelta

# 1. Initialize the Django setting configurations
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone

# Safe App Framework Imports
def safe_import(path, model_name):
    try:
        mod = __import__(path, fromlist=[model_name])
        return getattr(mod, model_name)
    except (ImportError, AttributeError):
        return None

Course = safe_import('courses.models', 'Course')
Enrollment = safe_import('courses.models', 'Enrollment')
StudentProfile = safe_import('profiles.models', 'StudentProfile')
TeacherProfile = safe_import('profiles.models', 'TeacherProfile')
Attendance = safe_import('courses.models', 'Attendance')
Grade = safe_import('courses.models', 'Grade')
Feedback = safe_import('feedback.models', 'Feedback')
Survey = safe_import('feedback.models', 'Survey')
Notification = safe_import('notifications.models', 'Notification')
DashboardConfig = safe_import('analytics.models', 'Dashboard') or safe_import('analytics.models', 'DashboardConfig')

User = get_user_model()

def populate_entire_system():
    print("🚀 Initiating Full-Scale Platform Data Injection...")

    # --- 1. USER & BASE ACCOUNTS ---
    admin_user, _ = User.objects.get_or_create(
        username="admin_neha",
        email="admin@stuanalytics.com",
        defaults={"first_name": "Neha", "last_name": "Shree", "is_staff": True, "is_superuser": True, "role": "admin"}
    )
    admin_user.set_password("password123")
    admin_user.save()

    teacher_user, _ = User.objects.get_or_create(
        username="teacher_sharma",
        email="sharma@stuanalytics.com",
        defaults={"first_name": "Rajesh", "last_name": "Sharma", "role": "teacher"}
    )
    teacher_user.set_password("password123")
    teacher_user.save()
    
    if TeacherProfile:
        TeacherProfile.objects.get_or_create(
            user=teacher_user,
            defaults={"employee_id": "TCH202601", "department": "technology", "designation": "Assistant Professor", "specialization": "Data Science", "years_of_experience": 5, "office_location": "Block-C, Room 402"}
        )

    print("✅ Base System Profiles Synchronized.")

    # --- 2. COURSES APP ---
    courses_list = []
    if Course:
        course_data = [
            {
                "code": "CS101", "title": "Introduction to Computer Science", "credits": 3,
                "syllabus": "This course covers fundamental concepts in computer science including algorithms, data structures, programming paradigms, and computational thinking. Students will learn Python programming basics, control flow, functions, and object-oriented principles.",
                "schedule": "Mon/Wed 9:00-10:30 AM",
            },
            {
                "code": "DS201", "title": "Data Science Foundations", "credits": 4,
                "syllabus": "A comprehensive introduction to data science covering statistical analysis, data wrangling, visualization, and machine learning fundamentals. Students work with real-world datasets using Python, pandas, and scikit-learn.",
                "schedule": "Tue/Thu 11:00 AM-12:30 PM",
            },
            {
                "code": "MAT102", "title": "Discrete Mathematics", "credits": 3,
                "syllabus": "Covers logic, set theory, combinatorics, graph theory, and number theory. Essential mathematical foundations for computer science and data science students.",
                "schedule": "Mon/Wed/Fri 2:00-3:00 PM",
            },
            {
                "code": "AI301", "title": "Machine Learning Fundamentals", "credits": 4,
                "syllabus": "Advanced course covering supervised and unsupervised learning, neural networks, ensemble methods, and model evaluation. Students implement ML algorithms and build predictive models for real-world applications.",
                "schedule": "Tue/Thu 9:00-10:30 AM",
            },
        ]
        for c in course_data:
            obj, _ = Course.objects.get_or_create(
                code=c["code"],
                defaults={
                    "title": c["title"],
                    "description": f"Comprehensive study modules exploring core themes of {c['title']}.",
                    "credits": c["credits"],
                    "max_students": 50,
                    "status": "active",
                    "teacher": teacher_user,
                    "syllabus": c["syllabus"],
                    "schedule": c["schedule"],
                    "room": f"Room {random.randint(100, 500)}",
                }
            )
            courses_list.append(obj)
        print(f"✅ Populated {len(courses_list)} Core Academic Courses.")

    # --- 3. STUDENTS & ANALYTICS RECORDS ---
    first_names = ["Arjun", "Rohan", "Priya", "Amit", "Ananya", "Rahul", "Sneha", "Vijay", "Kavya", "Deepak"]
    last_names = ["Verma", "Patil", "Nair", "Rao", "Kumar", "Joshi", "Gowda", "Das", "Mishra", "Reddy"]
    
    start_date = timezone.now() - timedelta(days=30)

    print("📊 Injecting detailed attendance logs, grades, and profile records...")
    
    # FIXED: Added back the proper clean loop syntax for structural student creation
    for i in range(15):
        uname = f"student_{101 + i}"
        
        stu, created = User.objects.get_or_create(
            username=uname,
            defaults={
                "email": f"{uname}@stuanalytics.edu",
                "first_name": random.choice(first_names),
                "last_name": random.choice(last_names),
                "role": "student"
            }
        )
        if created:
            stu.set_password("password123")
            stu.save()

        if StudentProfile:
            StudentProfile.objects.get_or_create(
                user=stu,
                defaults={
                    "student_id": f"STU2026_{100+i}",
                    "department": "Computer Science and Engineering",
                    "academic_year": "3rd Year",
                    "gpa": round(random.uniform(6.5, 9.8), 2),
                    "attendance_rate": random.randint(75, 98),
                    "learning_preference": random.choice(["visual", "auditory", "reading", "kinesthetic"]),
                    "bio": "Data Science specialization stream student."
                }
            )

        # Build attendance sheets and grade vectors
        for course in courses_list:
            if Attendance:
                for day in range(10):
                    Attendance.objects.get_or_create(
                        student=stu,
                        course=course,
                        date=(start_date + timedelta(days=day*2)).date(),
                        defaults={
                            "status": random.choice(["present", "present", "present", "absent", "late"]),
                            "notes": "Regular session track log."
                        }
                    )

            if Grade:
                try:
                    Grade.objects.get_or_create(
                        student=stu,
                        course=course,
                        title="Midterm Assessment",
                        grade_type="midterm",
                        defaults={
                            "score": random.randint(65, 98),
                            "max_score": 100,
                            "weight": 1.0,
                        }
                    )
                except Exception:
                    pass

    # --- 4. FEEDBACK & SURVEYS SYSTEM ---
    if Feedback and courses_list:
        student_users = list(User.objects.filter(role='student')[:10])
        comments = [
            "Excellent course content and presentation architecture.",
            "The assignments were challenging but highly educational.",
            "Good teaching pace, found the practical labs highly interactive.",
            "Needs slightly more coverage on database optimization topics.",
            "Well structured curriculum with helpful real-world examples.",
            "Could use more hands-on projects and group activities.",
        ]
        for course in courses_list:
            teacher = course.teacher or teacher_user
            for stu_user in student_users[:4]:
                try:
                    comment_text = random.choice(comments)
                    sentiment_val = random.choice(["positive", "positive", "neutral", "negative"])
                    Feedback.objects.get_or_create(
                        student=stu_user,
                        course=course,
                        defaults={
                            "teacher": teacher,
                            "rating": random.randint(3, 5),
                            "comment": comment_text,
                            "sentiment": sentiment_val,
                            "sentiment_score": round(random.uniform(0.1, 0.95), 2),
                            "is_anonymous": False,
                        }
                    )
                except Exception:
                    pass

    if Survey:
        Survey.objects.get_or_create(
            title="Mid-Semester Faculty Evaluation 2026",
            defaults={
                "description": "Standard institutional review evaluating system pacing and course delivery structures.",
                "is_active": True,
                "end_date": (timezone.now() + timedelta(days=15)).date()
            }
        )

    # --- 5. ENROLLMENTS ---
    if Enrollment and courses_list:
        student_users = list(User.objects.filter(role='student'))
        for stu_user in student_users:
            for course in random.sample(courses_list, k=min(2, len(courses_list))):
                try:
                    Enrollment.objects.get_or_create(
                        student=stu_user,
                        course=course,
                        defaults={"status": "active"}
                    )
                except Exception:
                    pass
        print(f"✅ Enrolled {len(student_users)} students across courses.")

    # --- 6. NOTIFICATIONS DISPATCH ---
    if Notification:
        student_users = list(User.objects.filter(role='student')[:5])
        notif_samples = [
            {"title": "Midterm Grades Published", "msg": "Your Machine Learning Fundamentals midterm exam performance grades are now available.", "priority": "medium"},
            {"title": "Attendance Warning Alert", "msg": "Your attendance rate for CS101 has dropped below the target institutional 85% threshold.", "priority": "high"},
            {"title": "System Server Migration Complete", "msg": "The Smart Education Analytics local file systems have been perfectly optimized.", "priority": "low"}
        ]
        for recipient_user in student_users:
            for ns in notif_samples:
                try:
                    Notification.objects.get_or_create(
                        recipient=recipient_user,
                        title=ns["title"],
                        defaults={
                            "message": ns["msg"],
                            "priority": ns["priority"],
                            "channel": "in_app",
                            "is_read": False,
                        }
                    )
                except Exception:
                    pass

    # --- 7. MOCK POWER BI DASHBOARDS CONNECTOR ---
    if DashboardConfig:
        try:
            DashboardConfig.objects.get_or_create(
                name="Shipment Business & Student Logistics Analyzer",
                defaults={"dashboard_type": "predictive", "report_id": "mock-report-001", "is_active": True}
            )
        except Exception:
            pass

    print("🎉 Core Database Matrices successfully seeded!")

if __name__ == "__main__":
    populate_entire_system()