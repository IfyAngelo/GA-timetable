from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import *
import random as rnd
from. forms import *

POPULATION_SIZE = 100
NUMB_OF_ELITE_SCHEDULES = 10
TOURNAMENT_SELECTION_SIZE = 10
MUTATION_RATE = 0.15


class Data:
    def __init__(self):
        self._rooms = Room.objects.all()
        self._meetingTimes = MeetingTime.objects.all()
        self._teachers = Teacher.objects.all()  # Changed from instructors
        self._subjects = Subject.objects.all()  # Changed from courses
        self._classlevels = ClassLevel.objects.all()  # Changed from depts

    def get_rooms(self): return self._rooms
    def get_teachers(self): return self._teachers
    def get_subjects(self): return self._subjects
    def get_classlevels(self): return self._classlevels
    def get_meetingTimes(self): return self._meetingTimes


class Schedule:
    def __init__(self):
        self._data = data
        self._classes = []
        self._numberOfConflicts = 0
        self._fitness = -1
        self._classNumb = 0
        self._isFitnessChanged = True

    def get_classes(self):
        self._isFitnessChanged = True
        return self._classes

    def get_numbOfConflicts(self): return self._numberOfConflicts

    def get_fitness(self):
        if self._isFitnessChanged:
            self._fitness = self.calculate_fitness()
            self._isFitnessChanged = False
        return self._fitness

    def initialize(self):
        classes = Class.objects.all()
        for class_obj in classes:
            class_level = class_obj.class_level
            # Increase periods for exam classes
            if class_obj.class_id.startswith(('JSS3', 'SS3')):
                n = class_obj.num_periods_per_week + 5  # Add extra periods for exam classes
            else:
                n = class_obj.num_periods_per_week
            
            # Get all subjects for this class level
            subjects = class_level.subjects.all()
            
            # Get all available teaching periods (excluding breaks and assembly)
            teaching_periods = MeetingTime.objects.exclude(
                time__in=['7:45 - 8:10', '10:50 - 11:20', '2:00 - 2:20']
            )
            
            # For Muslim teachers, exclude Friday prayer times
            muslim_teachers = Teacher.objects.filter(religion='Muslim')
            friday_prayer_times = MeetingTime.objects.filter(
                day='Friday',
                time__in=['12:00 - 12:40', '12:40 - 1:20', '1:20 - 2:00']
            )
            
            if n <= len(teaching_periods):
                for subject in subjects:
                    # Determine how many periods to allocate for this subject
                    periods_per_subject = max(1, n // len(subjects))
                    
                    for i in range(periods_per_subject):
                        # Get teachers who can teach this subject
                        subject_teachers = subject.teacher_set.all()
                        
                        if subject_teachers:
                            newClass = ClassHelper(self._classNumb, class_level, class_obj.class_id, subject)
                            self._classNumb += 1
                            
                            # Select a random teaching period, avoiding conflicts
                            available_periods = teaching_periods
                            
                            # For Muslim teachers, avoid Friday prayer times
                            muslim_teacher_ids = [t.id for t in muslim_teachers]
                            if newClass.teacher and newClass.teacher.id in muslim_teacher_ids:
                                available_periods = available_periods.exclude(
                                    day='Friday',
                                    time__in=['12:00 - 12:40', '12:40 - 1:20', '1:20 - 2:00']
                                )
                            
                            if available_periods:
                                newClass.set_meetingTime(available_periods[rnd.randrange(0, len(available_periods))])
                            
                            # Select appropriate room (lab if needed)
                            suitable_rooms = Room.objects.filter(is_lab=subject.requires_lab)
                            if suitable_rooms:
                                newClass.set_room(suitable_rooms[rnd.randrange(0, len(suitable_rooms))])
                            
                            newClass.set_teacher(subject_teachers[rnd.randrange(0, len(subject_teachers))])
                            self._classes.append(newClass)
            else:
                n = len(teaching_periods)
                for subject in subjects:
                    periods_per_subject = max(1, n // len(subjects))
                    
                    for i in range(periods_per_subject):
                        subject_teachers = subject.teacher_set.all()
                        
                        if subject_teachers:
                            newClass = ClassHelper(self._classNumb, class_level, class_obj.class_id, subject)
                            self._classNumb += 1
                            
                            # Select a random teaching period, avoiding conflicts
                            available_periods = teaching_periods
                            
                            # For Muslim teachers, avoid Friday prayer times
                            muslim_teacher_ids = [t.id for t in muslim_teachers]
                            if newClass.teacher and newClass.teacher.id in muslim_teacher_ids:
                                available_periods = available_periods.exclude(
                                    day='Friday',
                                    time__in=['12:00 - 12:40', '12:40 - 1:20', '1:20 - 2:00']
                                )
                            
                            if available_periods:
                                newClass.set_meetingTime(available_periods[rnd.randrange(0, len(available_periods))])
                            
                            suitable_rooms = Room.objects.filter(is_lab=subject.requires_lab)
                            if suitable_rooms:
                                newClass.set_room(suitable_rooms[rnd.randrange(0, len(suitable_rooms))])
                            
                            newClass.set_teacher(subject_teachers[rnd.randrange(0, len(subject_teachers))])
                            self._classes.append(newClass)

        return self

    def calculate_fitness(self):
        self._numberOfConflicts = 0
        classes = self.get_classes()
        
        # Track different types of conflicts separately
        teacher_conflicts = 0
        room_conflicts = 0
        class_time_conflicts = 0
        constraint_violations = 0
        free_periods = 0
        
        for i in range(len(classes)):
            # Check if class is scheduled during a break period (high penalty)
            if ("Break" in classes[i].meeting_time.time or 
                "Assembly" in classes[i].meeting_time.time):
                constraint_violations += 5  # Higher weight for fixed activity violations
                
            # Check if room is appropriate for subject (medium penalty)
            if classes[i].subject.requires_lab and not classes[i].room.is_lab:
                constraint_violations += 3
                
            # Check teacher availability (high penalty)
            for j in range(len(classes)):
                if j > i:
                    if (classes[i].meeting_time == classes[j].meeting_time):
                        if classes[i].teacher == classes[j].teacher:
                            teacher_conflicts += 2
                        if classes[i].room == classes[j].room:
                            room_conflicts += 2
                        if (classes[i].class_id == classes[j].class_id):
                            class_time_conflicts += 3  # High penalty for same class at same time
            
            # Check Muslim teacher constraint (medium penalty)
            if (classes[i].teacher.religion == 'Muslim' and 
                classes[i].meeting_time.day == 'Friday' and
                classes[i].meeting_time.time in ['12:00 - 12:40', '12:40 - 1:20', '1:20 - 2:00']):
                constraint_violations += 2
                
            # Check if exam classes have enough periods (medium penalty)
            if classes[i].class_id.startswith(('JSS3', 'SS3')):
                class_periods = sum(1 for cls in classes if cls.class_id == classes[i].class_id)
                if class_periods < 40:  # Increased threshold for exam classes
                    constraint_violations += (40 - class_periods) * 0.5
        
        # Count free periods (low penalty)
        for cls in classes:
            if cls.meeting_time.time in ['7:45 - 8:10', '10:50 - 11:20', '2:00 - 2:20']:
                continue
            free_periods += 1
        
        # Weighted sum of all conflicts
        self._numberOfConflicts = (
            teacher_conflicts + room_conflicts + class_time_conflicts + 
            constraint_violations + free_periods * 0.1
        )
            
        return 1 / (1.0 * self._numberOfConflicts + 1)


class Population:
    def __init__(self, size):
        self._size = size
        self._data = data
        self._schedules = [Schedule().initialize() for i in range(size)]

    def get_schedules(self):
        return self._schedules


class GeneticAlgorithm:
    def evolve(self, population):
        return self._mutate_population(self._crossover_population(population))

    def _crossover_population(self, pop):
        crossover_pop = Population(0)
        for i in range(NUMB_OF_ELITE_SCHEDULES):
            crossover_pop.get_schedules().append(pop.get_schedules()[i])
        i = NUMB_OF_ELITE_SCHEDULES
        while i < POPULATION_SIZE:
            schedule1 = self._select_tournament_population(pop).get_schedules()[0]
            schedule2 = self._select_tournament_population(pop).get_schedules()[0]
            crossover_pop.get_schedules().append(self._crossover_schedule(schedule1, schedule2))
            i += 1
        return crossover_pop

    def _mutate_population(self, population):
        for i in range(NUMB_OF_ELITE_SCHEDULES, POPULATION_SIZE):
            self._mutate_schedule(population.get_schedules()[i])
        return population

    def _crossover_schedule(self, schedule1, schedule2):
        crossoverSchedule = Schedule().initialize()
        for i in range(0, len(crossoverSchedule.get_classes())):
            if rnd.random() > 0.5:
                crossoverSchedule.get_classes()[i] = schedule1.get_classes()[i]
            else:
                crossoverSchedule.get_classes()[i] = schedule2.get_classes()[i]
        return crossoverSchedule

    def _mutate_schedule(self, mutateSchedule):
        schedule = Schedule().initialize()
        for i in range(len(mutateSchedule.get_classes())):
            if MUTATION_RATE > rnd.random():
                mutateSchedule.get_classes()[i] = schedule.get_classes()[i]
        return mutateSchedule

    def _select_tournament_population(self, pop):
        tournament_pop = Population(0)
        i = 0
        while i < TOURNAMENT_SELECTION_SIZE:
            tournament_pop.get_schedules().append(pop.get_schedules()[rnd.randrange(0, POPULATION_SIZE)])
            i += 1
        tournament_pop.get_schedules().sort(key=lambda x: x.get_fitness(), reverse=True)
        return tournament_pop


class ClassHelper:  # Renamed from Class to avoid conflict with model
    def __init__(self, id, class_level, class_id, subject):
        self.section_id = id
        self.class_level = class_level  # Changed from department
        self.subject = subject  # Changed from course
        self.teacher = None
        self.meeting_time = None
        self.room = None
        self.class_id = class_id  # Changed from section

    def get_id(self): return self.section_id

    def get_class_level(self): return self.class_level

    def get_subject(self): return self.subject

    def get_teacher(self): return self.teacher

    def get_meetingTime(self): return self.meeting_time

    def get_room(self): return self.room

    def set_teacher(self, teacher): self.teacher = teacher

    def set_meetingTime(self, meetingTime): self.meeting_time = meetingTime

    def set_room(self, room): self.room = room


data = Data()

def context_manager(schedule):
    classes = schedule.get_classes()
    
    # Create a structure organized by day and time slot
    timetable_data = {}
    
    # Initialize the structure with days
    days = [day[0] for day in DAYS_OF_WEEK]
    time_slots_list = [ts[0] for ts in time_slots]
    
    for day in days:
        timetable_data[day] = {}
        for time_slot in time_slots_list:
            # Fill fixed activities based on day and time slot
            if "Assembly" in time_slot:
                timetable_data[day][time_slot] = {'activity': 'Assembly/Morning Devotion'}
            elif "Lunch Break" in time_slot and day != "Wednesday":
                timetable_data[day][time_slot] = {'activity': 'Lunch Break'}
            elif "Short Break" in time_slot:
                timetable_data[day][time_slot] = {'activity': 'Short Break'}
            elif "Lesson Period" in time_slot:
                timetable_data[day][time_slot] = {'activity': 'Sports/Activities'}
            elif day == "Wednesday" and time_slot in ["10:10 - 10:50", "10:50 - 11:20", "11:20 - 12:00"]:
                timetable_data[day][time_slot] = {'activity': 'Sport Activities'}
            else:
                timetable_data[day][time_slot] = None
    
    # Fill the structure with class information
    for cls in classes:
        day = cls.meeting_time.day
        time_slot = cls.meeting_time.time
        
        # Skip if it's a fixed activity period (except for Wednesday sport activities)
        if (any(activity in time_slot for activity in ["Assembly", "Break", "Lesson"]) and 
            not (day == "Wednesday" and time_slot in ["10:10 - 10:50", "10:50 - 11:20", "11:20 - 12:00"])):
            continue
            
        class_info = {
            'subject': f'{cls.subject.subject_name} ({cls.subject.subject_code})',
            'room': f'{cls.room.r_number}',
            'teacher': f'{cls.teacher.name} ({cls.teacher.tid})',
            'is_class': True
        }
        
        # For Wednesday sport activities, we need to check if this time slot is already set
        if day == "Wednesday" and time_slot in ["10:10 - 10:50", "10:50 - 11:20", "11:20 - 12:00"]:
            # Don't overwrite sport activities with classes
            continue
            
        timetable_data[day][time_slot] = class_info
    
    return timetable_data

def home(request):
    return render(request, 'index.html', {})

def timetable(request):
    schedule = []
    population = Population(POPULATION_SIZE)
    generation_num = 0
    population.get_schedules().sort(key=lambda x: x.get_fitness(), reverse=True)
    geneticAlgorithm = GeneticAlgorithm()
    
    # Evaluation logging
    evaluation_log = []
    
    # Limit generations to prevent infinite loop
    max_generations = 50
    while population.get_schedules()[0].get_fitness() != 1.0 and generation_num < max_generations:
        generation_num += 1
        best_fitness = population.get_schedules()[0].get_fitness()
        best_conflicts = population.get_schedules()[0].get_numbOfConflicts()
        
        # Log evaluation metrics
        evaluation_log.append({
            'generation': generation_num,
            'best_fitness': best_fitness,
            'best_conflicts': best_conflicts,
            'average_fitness': sum(s.get_fitness() for s in population.get_schedules()) / POPULATION_SIZE
        })
        
        print(f'\n> Generation #{generation_num}')
        print(f'Best Fitness: {best_fitness}')
        print(f'Best Conflicts: {best_conflicts}')
        print(f'Average Fitness: {evaluation_log[-1]["average_fitness"]}')
        
        population = geneticAlgorithm.evolve(population)
        population.get_schedules().sort(key=lambda x: x.get_fitness(), reverse=True)
        schedule = population.get_schedules()[0]

    # Print final evaluation
    print("\n=== FINAL EVALUATION ===")
    print(f"Total Generations: {generation_num}")
    print(f"Best Fitness: {schedule.get_fitness()}")
    print(f"Conflicts: {schedule.get_numbOfConflicts()}")
    
    # Get all classes
    class_objs = Class.objects.all()
    
    # Create a list to store timetable data for each class
    class_timetables = []
    for class_obj in class_objs:
        # Filter schedule for this specific class
        class_schedule = [cls for cls in schedule.get_classes() if cls.class_id == class_obj.class_id]
        
        # Create a temporary schedule object for this class only
        temp_schedule = Schedule()
        temp_schedule._classes = class_schedule
        
        # Generate timetable data for this class
        timetable_data = context_manager(temp_schedule)
        
        # Convert the timetable data to a list format for easier template rendering
        timetable_list = []
        days = [day[0] for day in DAYS_OF_WEEK]
        time_slots_list = [ts[0] for ts in time_slots]
        
        for day in days:
            day_data = {'day': day, 'time_slots': []}
            for time_slot in time_slots_list:
                slot_info = timetable_data[day][time_slot]
                # Check if it's a class or an activity
                if slot_info and 'is_class' in slot_info:
                    day_data['time_slots'].append({
                        'time_slot': time_slot,
                        'class_info': slot_info,
                        'is_activity': False
                    })
                elif slot_info and 'activity' in slot_info:
                    day_data['time_slots'].append({
                        'time_slot': time_slot,
                        'activity': slot_info['activity'],
                        'is_activity': True
                    })
                else:
                    day_data['time_slots'].append({
                        'time_slot': time_slot,
                        'is_free': True
                    })
            timetable_list.append(day_data)
        
        class_timetables.append({
            'class_obj': class_obj,
            'timetable': timetable_list,
            'time_slots': time_slots_list
        })
    
    return render(request, 'timetable.html', {
        'class_timetables': class_timetables,
        'time_slots': [ts[0] for ts in time_slots],
        'evaluation_log': evaluation_log  # Pass evaluation log to template if needed
    })

def add_teacher(request):  # Changed from add_instructor
    form = TeacherForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('addteacher')
    context = {
        'form': form
    }
    return render(request, 'addteacher.html', context)  # You might want to rename this template


def teacher_list_view(request):  # Changed from inst_list_view
    context = {
        'teachers': Teacher.objects.all()  # Changed from instructors
    }
    return render(request, 'teacherlist.html', context)  # You might want to rename this template


def delete_teacher(request, pk):  # Changed from delete_instructor
    teacher = Teacher.objects.filter(pk=pk)  # Changed from Instructor
    if request.method == 'POST':
        teacher.delete()
        return redirect('editteacher')  # Changed from editinstructor
    return render(request, 'delete_confirm.html', {'object': teacher})


def add_room(request):
    form = RoomForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('addroom')
    context = {
        'form': form
    }
    return render(request, 'addrm.html', context)


def room_list(request):
    context = {
        'rooms': Room.objects.all()
    }
    return render(request, 'rmlist.html', context)


def delete_room(request, pk):
    rm = Room.objects.filter(pk=pk)
    if request.method == 'POST':
        rm.delete()
        return redirect('editrooms')
    return render(request, 'delete_confirm.html', {'object': rm})


def meeting_list_view(request):
    context = {
        'meeting_times': MeetingTime.objects.all()
    }
    return render(request, 'mtlist.html', context)


def add_meeting_time(request):
    form = MeetingTimeForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('addmeetingtime')
        else:
            print('Invalid')
    context = {
        'form': form
    }
    return render(request, 'addmt.html', context)


def delete_meeting_time(request, pk):
    mt = MeetingTime.objects.filter(pk=pk)
    if request.method == 'POST':
        mt.delete()
        return redirect('editmeetingtime')
    return render(request, 'delete_confirm.html', {'object': mt})


def subject_list_view(request):  # Changed from course_list_view
    context = {
        'subjects': Subject.objects.all()  # Changed from courses
    }
    return render(request, 'subjectlist.html', context)  # You might want to rename this template


def add_subject(request):  # Changed from add_course
    form = SubjectForm(request.POST or None)  # Changed from CourseForm
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('addsubject')  # Changed from addcourse
        else:
            print('Invalid')
    context = {
        'form': form
    }
    return render(request, 'addsubject.html', context)  # You might want to rename this template


def delete_subject(request, pk):  # Changed from delete_course
    subject = Subject.objects.filter(pk=pk)  # Changed from Course
    if request.method == 'POST':
        subject.delete()
        return redirect('editsubject')  # Changed from editcourse
    return render(request, 'delete_confirm.html', {'object': subject})


def add_classlevel(request):  # Changed from add_department
    form = ClassLevelForm(request.POST or None)  # Changed from DepartmentForm
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('addclasslevel')  # Changed from adddepartment
    context = {
        'form': form
    }
    return render(request, 'addclasslevel.html', context)  # You might want to rename this template


def classlevel_list(request):  # Changed from department_list
    context = {
        'classlevels': ClassLevel.objects.all()  # Changed from departments
    }
    return render(request, 'classlevellist.html', context)  # You might want to rename this template


def delete_classlevel(request, pk):  # Changed from delete_department
    classlevel = ClassLevel.objects.filter(pk=pk)  # Changed from Department
    if request.method == 'POST':
        classlevel.delete()
        return redirect('editclasslevel')  # Changed from editdepartment
    return render(request, 'delete_confirm.html', {'object': classlevel})


def add_class(request):  # Changed from add_section
    form = ClassForm(request.POST or None)  # Changed from SectionForm
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('addclass')  # Changed from addsection
    context = {
        'form': form
    }
    return render(request, 'addclass.html', context)  # You might want to rename this template


def class_list(request):  # Changed from section_list
    context = {
        'classes': Class.objects.all()  # Changed from sections
    }
    return render(request, 'classlist.html', context)  # You might want to rename this template


def delete_class(request, pk):  # Changed from delete_section
    class_obj = Class.objects.filter(pk=pk)  # Changed from Section
    if request.method == 'POST':
        class_obj.delete()
        return redirect('editclass')  # Changed from editsection
    return render(request, 'delete_confirm.html', {'object': class_obj})