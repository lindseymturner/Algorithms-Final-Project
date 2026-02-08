import csv
import random


def get_data_list_of_dicts(filename):
    lst = []
    with open(filename) as f:
        f_csv = csv.DictReader(f)
        for row in f_csv:
            lst.append(row)
    return lst


# Identify AUD rooms and find all courses taught there
def get_aud_courses(list_of_dicts):
    AUD_ROOMS = {"STOAUD", "SHAAUD", "CHSAUD"}  # known auditoriums

    aud_courses = set()

    for d in list_of_dicts:
        room = d["Facil ID 1"]
        course = d["Course ID"]
        subj = d["Subject"]
        campus = d["College"]

        if campus != "H":
            continue

        if room in AUD_ROOMS:
            if subj and course and course.isdigit():
                key = subj + course
                aud_courses.add(key)

    return aud_courses


# Build base student prefs
def get_student_prefs(list_of_dicts):
    student_prefs = {}

    for d in list_of_dicts:
        if d["College"] != "H" or d["Status"] != "E":
            continue

        student = d["Student"]
        subj = d["Subject"]
        cid = d["Course ID"]

        if not cid.isdigit():
            continue

        key = subj + cid

        if student not in student_prefs:
            student_prefs[student] = [key]
        else:
            student_prefs[student].append(key)

    return student_prefs


# Every student must request at least one AUD course
def enforce_aud_rule(student_prefs, aud_courses):
    aud_pool = list(aud_courses)

    for student in student_prefs:
        prefs = student_prefs[student]

        # Does student already have any AUD course?
        has_aud = any(c in aud_courses for c in prefs)

        if has_aud:
            continue

        # Must assign them one
        replacement = random.choice(aud_pool)

        # avoid duplicates
        while replacement in prefs:
            replacement = random.choice(aud_pool)

        # Replace LAST request
        prefs[-1] = replacement

    return student_prefs


def write_prefs_to_file(student_prefs, filename):
    with open(filename, 'w') as f:
        f.write("Students\t" + str(len(student_prefs)) + "\n")

        for student in student_prefs:
            towrite = student + "\t"

            for course in student_prefs[student]:
                # Remove subject
                cid = course
                for i, c in enumerate(course):
                    if c.isdigit():
                        cid = course[i:]
                        break
                towrite += cid + " "

            towrite += "\n"
            f.write(towrite)

data = get_data_list_of_dicts("haverfordEnrollmentDataS14.csv")
aud_courses = get_aud_courses(data)
student_prefs = get_student_prefs(data)

student_prefs = enforce_aud_rule(student_prefs, aud_courses)

write_prefs_to_file(student_prefs, "audPrefsOut.txt")
print("AUD-constrained prefs written to audPrefsOut.txt")
