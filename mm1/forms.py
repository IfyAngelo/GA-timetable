from django.forms import ModelForm
from. models import *
from django import forms

class RoomForm(ModelForm):
    class Meta:
        model = Room
        fields = [
            'r_number',
            'seating_capacity',
            'is_lab'
        ]

class TeacherForm(ModelForm):
    class Meta:
        model = Teacher
        fields = [
            'tid',
            'name',
            'religion',  # Added
            'subjects'
        ]

class MeetingTimeForm(ModelForm):
    class Meta:
        model = MeetingTime
        fields = [
            'pid',
            'time',
            'day'
        ]
        widgets = {
            'pid': forms.TextInput(),
            'time': forms.Select(),
            'day': forms.Select(),
        }

class SubjectForm(ModelForm):  # Changed from CourseForm
    class Meta:
        model = Subject
        fields = ['subject_code', 'subject_name', 'is_core', 'requires_lab']

class ClassLevelForm(ModelForm):  # Changed from DepartmentForm
    class Meta:
        model = ClassLevel
        fields = ['level_name', 'subjects']

class ClassForm(ModelForm):  # Changed from SectionForm
    class Meta:
        model = Class
        fields = ['class_id', 'class_level', 'num_periods_per_week']