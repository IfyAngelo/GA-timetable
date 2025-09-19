from django.contrib import admin
from.models import *

admin.site.register(Room)
admin.site.register(Teacher)  # Changed from Instructor
admin.site.register(MeetingTime)
admin.site.register(Subject)  # Changed from Course
admin.site.register(ClassLevel)  # Changed from Department
admin.site.register(Class)  # Changed from Section