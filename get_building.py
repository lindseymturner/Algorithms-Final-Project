import csv
import sys
import random

def get_data_list_of_dicts(filename):
    lst = []
    with open(filename) as f:
        f_csv = csv.DictReader(f)
        for row in f_csv:
            lst.append(row)
    return lst

def get_building(list_of_dicts):
    building_course_map={}
    course_building_map={}
    for n in list_of_dicts:
        building=n["Building 1"]
        if not building:
            continue
        subject=n["Subject"]
        courseid=n["Course ID"]
        if building in building_course_map:
            building_course_map[building].add(subject+courseid)
        else:
            building_course_map[building]={subject+courseid}
        course_building_map[subject+courseid]=building
    print(building_course_map)
    return building_course_map, course_building_map


def get_student_prefs_enrolled(list_of_dicts, building_course_map, course_building_map):
    student_prefs = {}
    for d in list_of_dicts:
        student = d["Student"]
        subject=d["Subject"]
        courseid = d["Course ID"]
        status = d["Status"]
        if status == "E":
            if student in student_prefs:
                firstcourse=student_prefs[student][0]
                building=course_building_map[firstcourse]
                if subject+courseid not in course_building_map:
                    continue
                if course_building_map[subject+courseid]==building:
                    student_prefs[student].append(subject+courseid)
                else:
                    addcourse=random.choice(list(building_course_map[building]))
                    num_courses_req=len(student_prefs[student])
                    courses_in_building=len(building_course_map[building])
                    if num_courses_req>=courses_in_building:
                        continue
                    while addcourse in student_prefs[student]:
                        addcourse=random.choice(list(building_course_map[building]))
                    student_prefs[student].append(addcourse)
            else:
                student_prefs[student] = [subject+courseid]
    return student_prefs

def write_prefs_to_file(student_prefs, filename):
    with open(filename, 'w') as f:
        f.write("Students\t" + str(len(student_prefs)) + "\n")
        for student in student_prefs:
            towrite = student + "\t"
            for course in student_prefs[student]:
                for i,c in enumerate(course):
                    if c.isdigit():
                        course=course[i:]
                        break
                towrite += course + " "
            towrite += "\n"
            f.write(towrite)

data=get_data_list_of_dicts("haverfordEnrollmentDataS14.csv")
map1,map2=get_building(data)
student_prefs=get_student_prefs_enrolled(data,map1,map2)
write_prefs_to_file(student_prefs,"buildingPrefsOut.txt")
