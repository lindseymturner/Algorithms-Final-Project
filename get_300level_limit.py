import csv
import random


def get_data_list_of_dicts(filename):
    lst = []
    with open(filename) as f:
        f_csv = csv.DictReader(f)
        for row in f_csv:
            lst.append(row)
    return lst


# Extract valid Haverford courses grouped by numeric level
def get_course_levels(list_of_dicts):
    lvl100 = set()
    lvl200 = set()
    lvl300 = set()

    for d in list_of_dicts:
        if d["College"] != "H":
            continue

        subject = d["Subject"]
        cid = d["Course ID"]

        # skip weird ID formats
        if not cid.isdigit() or len(cid) != 3:
            continue

        num = int(cid)

        key = subject + cid

        if 100 <= num <= 199:
            lvl100.add(key)
        elif 200 <= num <= 299:
            lvl200.add(key)
        elif 300 <= num <= 399:
            lvl300.add(key)

    return lvl100, lvl200, lvl300


# Build initial student prefs from enrollment
def get_student_prefs(list_of_dicts):
    student_prefs = {}

    for d in list_of_dicts:
        if d["College"] != "H" or d["Status"] != "E":
            continue

        student = d["Student"]
        subject = d["Subject"]
        cid = d["Course ID"]

        key = subject + cid

        if student not in student_prefs:
            student_prefs[student] = [key]
        else:
            student_prefs[student].append(key)

    return student_prefs


# Scenario 4: enforce at most one 300-level course per student
def enforce_300_level_rule(student_prefs, lvl100, lvl200, lvl300):
    mid_level_pool = list(lvl100 | lvl200)  # courses eligible as replacements

    for student in student_prefs:
        prefs = student_prefs[student]

        # find all 300-level requests
        three_hundreds = [c for c in prefs if c in lvl300]

        if len(three_hundreds) <= 1:
            continue

        # allow the first 300-level course they requested
        allowed = three_hundreds[0]
        to_replace = three_hundreds[1:]  # everything else must be replaced

        for course in to_replace:
            # pick a replacement that is not already in prefs
            replacement = random.choice(mid_level_pool)
            while replacement in prefs:
                replacement = random.choice(mid_level_pool)

            # replace in list
            idx = prefs.index(course)
            prefs[idx] = replacement

    return student_prefs


# Write to prefs file
def write_prefs_to_file(student_prefs, filename):
    with open(filename, 'w') as f:
        f.write("Students\t" + str(len(student_prefs)) + "\n")

        for student in student_prefs:
            towrite = student + "\t"

            for course in student_prefs[student]:
                # Remove subject letters
                cid_only = course
                for i, c in enumerate(course):
                    if c.isdigit():
                        cid_only = course[i:]
                        break
                towrite += cid_only + " "

            towrite += "\n"
            f.write(towrite)


data = get_data_list_of_dicts("haverfordEnrollmentDataS14.csv")
lvl100, lvl200, lvl300 = get_course_levels(data)
student_prefs = get_student_prefs(data)
student_prefs = enforce_300_level_rule(student_prefs, lvl100, lvl200, lvl300)

write_prefs_to_file(student_prefs, "levelPrefsOut.txt")
print("300-level limit prefs written to levelPrefsOut.txt")
