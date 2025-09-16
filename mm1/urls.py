from django.contrib import admin
from django.urls import path, include
from. import views

urlpatterns = [
    path('', views.home, name='home'),
    path('timetable_generation/', views.timetable, name='timetable'),
    path('add_room/', views.add_room, name='addroom'),
    path('add_teacher/', views.add_teacher, name='addteacher'),
    path('teacher_list/', views.teacher_list_view, name='editteacher'),
    path('add_meetingtime/', views.add_meeting_time, name='addmeetingtime'),
    path('meetingtime_list/', views.meeting_list_view, name='editmeetingtime'),
    path('add_subject/', views.add_subject, name='addsubject'),
    path('subject_list/', views.subject_list_view, name='editsubject'),
    path('add_classlevel/', views.add_classlevel, name='addclasslevel'),
    path('delete_meetingtime/<str:pk>/', views.delete_meeting_time, name='deletemeetingtime'),
    path('delete_subject/<str:pk>/', views.delete_subject, name='deletesubject'),
    path('delete_teacher/<int:pk>/', views.delete_teacher, name='deleteteacher'),
    path('room_list/', views.room_list, name='editrooms'),
    path('delete_room/<int:pk>/', views.delete_room, name='deleteroom'),
    path('classlevel_list/', views.classlevel_list, name='editclasslevel'),
    path('delete_classlevel/<int:pk>/', views.delete_classlevel, name='deleteclasslevel'),
    path('add_class/', views.add_class, name='addclass'),
    path('class_list/', views.class_list, name='editclass'),
    path('delete_class/<str:pk>/', views.delete_class, name='deleteclass'),
]

# urlpatterns = [
#     path('', views.home, name='home'),
#     path('timetable_generation/', views.timetable, name='timetable'),
#     path('add_room/', views.add_room, name='addroom'),
#     path('add_instructor/', views.add_instructor, name='addinstructor'),
#     path('instructor_list/', views.inst_list_view, name='editinstructor'),
#     path('add_meetingtime/', views.add_meeting_time, name='addmeetingtime'),
#     path('meetingtime_list/', views.meeting_list_view, name='editmeetingtime'),
#     path('add_course/', views.add_course, name='addcourse'),
#     path('course_list/', views.course_list_view, name='editcourse'),
#     path('add_department/', views.add_department, name='adddepartment'),
#     path('delete_meetingtime/<str:pk>/', views.delete_meeting_time, name='deletemeetingtime'),
#     path('delete_course/<str:pk>/', views.delete_course, name='deletecourse'),
#     path('delete_instructor/<int:pk>/', views.delete_instructor, name='deleteinstructor'),
#     path('room_list/', views.room_list, name='editrooms'),
#     path('delete_room/<int:pk>/', views.delete_room, name='deleteroom'),
#     path('department_list/', views.department_list, name='editdepartment'),
#     path('delete_department/<int:pk>/', views.delete_department, name='deletedepartment'),
#     path('add_section/', views.add_section, name='addsection'),
#     path('section_list/', views.section_list, name='editsection'),
#     path('delete_section/<str:pk>/', views.delete_section, name='deletesection'),

# ]
