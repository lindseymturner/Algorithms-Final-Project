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


#   econ_courses: set of all ECON Subject+ID courses
def get_econ_courses(list_of_dicts):
    econ_courses = set()

    for d in list_of_dicts:
        campus = d["College"]
        if campus != "H":
            continue

        subject = d["Subject"]
        courseid = d["Course ID"]

        # Add only ECON courses
        if subject == "ECON" and courseid != "":
            econ_courses.add(subject + courseid)

    return econ_courses



#   Every student must have at least one ECON course request.
#   If they don't, replace their last requested
#   course with a random ECON course.
def get_student_prefs_force_econ(list_of_dicts, econ_courses):
    student_prefs = {}

    for d in list_of_dicts:
        student = d["Student"]
        campus = d["College"]
        status = d["Status"]
        if campus != "H" or status != "E":
            continue

        subject = d["Subject"]
        cid = d["Course ID"]
        course_key = subject + cid

        if student not in student_prefs:
            student_prefs[student] = [course_key]
        else:
            student_prefs[student].append(course_key)

    econ_list = list(econ_courses)

    for student in student_prefs:
        prefs = student_prefs[student]

        # Check if already requested ECON
        has_econ = False
        for c in prefs:
            if c in econ_courses:
                has_econ = True
                break

        # If missing ECON, replace last course
        if not has_econ and len(econ_list) > 0:
            new_course = random.choice(econ_list)
            prefs[-1] = new_course

    return student_prefs



def write_prefs_to_file(student_prefs, filename):
    with open(filename, 'w') as f:
        f.write("Students\t" + str(len(student_prefs)) + "\n")
        for student in student_prefs:
            towrite = student + "\t"
            for course in student_prefs[student]:
                # Strip subject prefix → "ECON105" → "105"
                stripped = course
                for i, c in enumerate(course):
                    if c.isdigit():
                        stripped = course[i:]
                        break
                towrite += stripped + " "
            towrite += "\n"
            f.write(towrite)


data = get_data_list_of_dicts("haverfordEnrollmentDataS14.csv")
econ_courses = get_econ_courses(data)
student_prefs = get_student_prefs_force_econ(data, econ_courses)
write_prefs_to_file(student_prefs, "econPrefsOut.txt")

print("ECON-forced student prefs written to econPrefsOut.txt")
