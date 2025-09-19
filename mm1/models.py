from django.db import models
import random as rnd
from django.db import models
import math
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save, post_delete
from datetime import timedelta, date

# Updated time slots for the new schedule
time_slots = (
    ('7:45 - 8:10', '7:45 - 8:10 (Assembly)'),
    ('8:10 - 8:50', '8:10 - 8:50 (Period 1)'),
    ('8:50 - 9:30', '8:50 - 9:30 (Period 2)'),
    ('9:30 - 10:10', '9:30 - 10:10 (Period 3)'),
    ('10:10 - 10:50', '10:10 - 10:50 (Period 4)'),
    ('10:50 - 11:20', '10:50 - 11:20 (Lunch Break)'),
    ('11:20 - 12:00', '11:20 - 12:00 (Period 5)'),
    ('12:00 - 12:40', '12:00 - 12:40 (Period 6)'),
    ('12:40 - 1:20', '12:40 - 1:20 (Period 7)'),
    ('1:20 - 2:00', '1:20 - 2:00 (Period 8)'),
    ('2:00 - 2:20', '2:00 - 2:20 (Short Break)'),
    ('2:20 - 3:00', '2:20 - 3:00 (Lesson Period)'),
)

DAYS_OF_WEEK = (
    ('Monday', 'Monday'),
    ('Tuesday', 'Tuesday'),
    ('Wednesday', 'Wednesday'),
    ('Thursday', 'Thursday'),
    ('Friday', 'Friday'),
)

# Class levels in Nigerian secondary schools
CLASS_LEVELS = (
    ('JSS1', 'JSS1'),
    ('JSS2', 'JSS2'),
    ('JSS3', 'JSS3'),
    ('SS1', 'SS1'),
    ('SS2', 'SS2'),
    ('SS3', 'SS3'),
)

RELIGION_CHOICES = (
    ('Christian', 'Christian'),
    ('Muslim', 'Muslim'),
    ('Other', 'Other'),
)

class Room(models.Model):
    id = models.BigAutoField(primary_key=True)
    r_number = models.CharField(max_length=6)
    seating_capacity = models.IntegerField(default=0)
    is_lab = models.BooleanField(default=False)  # For science practicals

    def __str__(self):
        return self.r_number

class Teacher(models.Model):
    id = models.BigAutoField(primary_key=True)
    tid = models.CharField(max_length=6)
    name = models.CharField(max_length=25)
    religion = models.CharField(max_length=10, choices=RELIGION_CHOICES, default='Christian')  # New field
    subjects = models.ManyToManyField('Subject', blank=True)

    def __str__(self):
        return f'{self.tid} {self.name}'

class MeetingTime(models.Model):
    pid = models.CharField(max_length=4, primary_key=True)
    time = models.CharField(max_length=50, choices=time_slots, default='8:00 - 8:40')
    day = models.CharField(max_length=15, choices=DAYS_OF_WEEK)

    def __str__(self):
        return f'{self.pid} {self.day} {self.time}'

class Subject(models.Model):  # Changed from Course to Subject
    subject_code = models.CharField(max_length=5, primary_key=True)
    subject_name = models.CharField(max_length=40)
    is_core = models.BooleanField(default=True)  # Core or elective subject
    requires_lab = models.BooleanField(default=False)  # If subject needs lab

    def __str__(self):
        return f'{self.subject_code} {self.subject_name}'

class ClassLevel(models.Model):  # Changed from Department to ClassLevel
    id = models.BigAutoField(primary_key=True)
    level_name = models.CharField(max_length=10, choices=CLASS_LEVELS)
    subjects = models.ManyToManyField(Subject)
    
    @property
    def get_subjects(self):
        return self.subjects

    def __str__(self):
        return self.level_name

class Class(models.Model):  # Changed from Section to Class
    class_id = models.CharField(max_length=25, primary_key=True)  # e.g., JSS1A, SS2B
    class_level = models.ForeignKey(ClassLevel, on_delete=models.CASCADE, related_name='classes')
    num_periods_per_week = models.IntegerField(default=0)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, blank=True, null=True)
    meeting_time = models.ForeignKey(MeetingTime, on_delete=models.CASCADE, blank=True, null=True)
    room = models.ForeignKey(Room, on_delete=models.CASCADE, blank=True, null=True, related_name='classes')
    teacher = models.ForeignKey(Teacher, on_delete=models.CASCADE, blank=True, null=True, related_name='classes')

    def set_room(self, room):
        class_obj = Class.objects.get(pk=self.class_id)
        class_obj.room = room
        class_obj.save()

    def set_meetingTime(self, meetingTime):
        class_obj = Class.objects.get(pk=self.class_id)
        class_obj.meeting_time = meetingTime
        class_obj.save()

    def set_teacher(self, teacher):
        class_obj = Class.objects.get(pk=self.class_id)
        class_obj.teacher = teacher
        class_obj.save()

    def __str__(self):
        return self.class_id

'''
class Data(models.Manager):
    def __init__(self):
        self._rooms = Room.objects.all()
        self._meetingTimes = MeetingTime.objects.all()
        self._instructors = Instructor.objects.all()
        self._courses = Course.objects.all()
        self._depts = Department.objects.all()

    def get_rooms(self): return self._rooms

    def get_instructors(self): return self._instructors

    def get_courses(self): return self._courses

    def get_depts(self): return self._depts

    def get_meetingTimes(self): return self._meetingTimes

    def get_numberOfClasses(self): return self._numberOfClasses

'''








