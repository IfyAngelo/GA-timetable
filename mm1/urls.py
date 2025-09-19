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