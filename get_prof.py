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


#   prof_course_map: professor -> set of Subject+CourseID
#   course_prof_map: Subject+CourseID -> professor
def get_professor_maps(list_of_dicts):
    prof_course_map = {}
    course_prof_map = {}

    for d in list_of_dicts:
        campus = d["College"]
        if campus != "H":
            continue

        prof = d["Instructor ID"]
        if prof == "":
            continue    # skip courses without instructor

        subject = d["Subject"]
        cid = d["Course ID"]
        course_key = subject + cid

        # course → professor
        course_prof_map[course_key] = prof

        # professor → all courses they teach
        if prof in prof_course_map:
            prof_course_map[prof].add(course_key)
        else:
            prof_course_map[prof] = {course_key}

    return prof_course_map, course_prof_map



#   All student requests must match the professor of the
#   first requested course.
def get_student_prefs_prof_locked(list_of_dicts, prof_course_map, course_prof_map):
    student_prefs = {}

    for d in list_of_dicts:
        student = d["Student"]
        subject = d["Subject"]
        courseid = d["Course ID"]
        status = d["Status"]
        campus = d["College"]

        if status != "E" or campus != "H":
            continue

        course_key = subject + courseid

        # Skip courses lacking prof info
        if course_key not in course_prof_map:
            continue

        course_prof = course_prof_map[course_key]

        # First course sets the prof lock
        if student not in student_prefs:
            student_prefs[student] = [course_key]
            continue

        # Get prof of the student's first course
        first_course = student_prefs[student][0]
        locked_prof = course_prof_map[first_course]

        # If current course uses the same prof, accept it
        if course_prof == locked_prof:
            student_prefs[student].append(course_key)
        else:
            # Replace with a random course taught by same prof
            allowed = list(prof_course_map[locked_prof])

            # Avoid duplicates
            allowed = [c for c in allowed if c not in student_prefs[student]]

            if not allowed:
                continue

            addcourse = random.choice(allowed)
            student_prefs[student].append(addcourse)

    return student_prefs


# Write prefs
def write_prefs_to_file(student_prefs, filename):
    with open(filename, 'w') as f:
        f.write("Students\t" + str(len(student_prefs)) + "\n")
        for student in student_prefs:
            towrite = student + "\t"
            for course in student_prefs[student]:
                # Remove subject prefix
                stripped = course
                for i, c in enumerate(course):
                    if c.isdigit():
                        stripped = course[i:]
                        break
                towrite += stripped + " "
            towrite += "\n"
            f.write(towrite)



data = get_data_list_of_dicts("haverfordEnrollmentDataS14.csv")
prof_course_map, course_prof_map = get_professor_maps(data)
student_prefs = get_student_prefs_prof_locked(data, prof_course_map, course_prof_map)
write_prefs_to_file(student_prefs, "professorPrefsOut.txt")

print("Professor-locked preferences written to professorPrefsOut.txt")
