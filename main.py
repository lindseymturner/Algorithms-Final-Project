import sys

############################################################
# Function: parse_constraints
# Reads the constraint file (rooms, classes, teachers, times)
# and initializes data structures for rooms, courses, and times.
############################################################
def parse_constraints(filename):
    rooms = {}
    courses = {}  # courses will be filled from Teachers section
    times = []
    profs = set()

    with open(filename) as f:
        lines = [line.strip() for line in f if line.strip()]

    i = 0
    while i < len(lines):
        parts = lines[i].split()

        # --- Class Times ---
        if parts[0] == "Class" and parts[1] == "Times":
            n = int(parts[2])
            i += 1
            for _ in range(n):
                times.append(lines[i].strip())
                i += 1
            continue

        # --- Rooms ---
        if parts[0] == "Rooms":
            n = int(parts[1])
            i += 1
            for _ in range(n):
                room, cap = lines[i].split()
                rooms[room] = {"cap": int(cap)}
                i += 1
            continue

        # --- Classes ---
        if parts[0] == "Classes":
            # We ignore the number; actual course list comes from teachers section
            i += 1
            continue

        # --- Teachers ---
        if parts[0] == "Teachers":
            n = int(parts[1])
            i += 1
            for _ in range(n):
                parts2 = lines[i].split()
                if len(parts2) >= 2:
                    cid, prof = parts2[0], parts2[1]
                    courses[cid] = {
                        "prof": prof,
                        "demand": 0,
                        "room": None,
                        "time": None,
                        "enrolled": []
                    }
                    profs.add(prof)
                i += 1
            continue

        i += 1

    return rooms, courses, set(times), profs


############################################################
# Function: parse_prefs
# Reads student preferences file, updates course demand,
# and builds student request lists.
############################################################
############################################################
# Function: parse_prefs
# Reads student preferences file, updates course demand,
# and builds student request lists and course→student mapping.
############################################################
def parse_prefs(filename, courses, times):
    students = []
    course_requests = {c: [] for c in courses}   # map course -> list of student IDs

    with open(filename) as f:
        for line in f:
            parts = line.strip().split()
            if not parts or parts[0] == "Students":
                continue
            sid, *reqs = parts
            reqs = [str(c) for c in reqs]
            students.append({
                "name": str(sid),
                "req": reqs,
                "hasClassAt": {t: False for t in times}
            })
            # Update demand counts and course request lists
            for c in reqs:
                if c in courses:
                    courses[c]["demand"] += 1
                    course_requests[c].append(str(sid))
    return students, course_requests


############################################################
# Function: assign_classes
# Greedily assigns courses to rooms and times:
# - Courses sorted by demand (high → low)
# - Rooms sorted by capacity (large → small)
# - Professors and rooms must both be free at that time
############################################################
def assign_classes(courses, rooms, times, students, course_requests):
    # Normalize deterministic orders
    times_list = sorted(list(times), key=lambda x: int(x))
    room_list  = sorted(rooms.keys(), key=lambda r: rooms[r]["cap"], reverse=True)
    course_list = sorted(courses.keys(), key=lambda c: courses[c]["demand"], reverse=True)

    # Availability/capacity maps
    roomFree   = {(r, t): True for r in rooms for t in times_list}
    roomRemCap = {(r, t): rooms[r]["cap"] for r in rooms for t in times_list}
    profFree   = {(c["prof"], t): True for c in courses.values() for t in times_list}

    # Greedy placement: most popular course first, biggest room first, earliest time first
    for cname in course_list:
        p = courses[cname]["prof"]
        placed = False
        for r in room_list:
            for t in times_list:
                if roomFree[(r, t)] and profFree[(p, t)]:
                    courses[cname]["room"] = r
                    courses[cname]["time"] = t
                    roomFree[(r, t)] = False
                    profFree[(p, t)] = False
                    placed = True
                    break
            if placed:
                break
        if not placed:
            # leave unscheduled if no legal (room,time) exists
            pass

    return roomRemCap



############################################################
# Function: enroll_students
# Enrolls students greedily:
# - Each student requests up to 4 courses
# - Check if the class has room and no time conflict
# - Updates SPV (Student Preference Value)
############################################################
def enroll_students(courses, roomRemCap, students):
    SPV = 0
    for s in students:
        for cname in s["req"]:
            c = courses.get(cname)
            if c and c["room"] and c["time"]:
                r, t = c["room"], c["time"]
                if roomRemCap[(r, t)] > 0 and not s["hasClassAt"][t]:
                    c["enrolled"].append(s["name"])
                    roomRemCap[(r, t)] -= 1
                    s["hasClassAt"][t] = True
                    SPV += 1
    return SPV


############################################################
# Function: write_schedule
# Outputs final schedule file and prints SPV, BestCase, Fit
############################################################
def write_schedule(outfile, courses, course_requests, students, SPV):
    BestCase = sum([len(v) for v in course_requests.values()])
    Fit = SPV / BestCase if BestCase > 0 else 0
    with open(outfile, "w") as f:
        # Write header exactly how is_valid.pl expects it
        f.write("Course\tRoom\tTeacher\tTime\tStudents\n")
        for cname, c in courses.items():
            if c["room"] and c["time"]:
                student_str = " ".join(c["enrolled"])
                # Write tab-separated line
                line = [cname, c["room"], c["prof"], c["time"], student_str]
                f.write("\t".join(map(str, line)) + "\n")
    print("=========================================")
    print("Student Preference Value =", SPV)
    print("Best Case =", BestCase)
    print("Fit =", Fit)
    print("=========================================")



############################################################
# Main entry point
############################################################
def main():
    if len(sys.argv) < 4:
        print("Usage: python3 MyMain.py <constraints.txt> <prefs.txt> <schedule.txt>")
        sys.exit(1)

    constraints, prefs, schedule = sys.argv[1], sys.argv[2], sys.argv[3]
    # Step 1: Parse constraints
    rooms, courses, times, profs = parse_constraints(constraints)

    # Step 2: Parse student preferences and build demand
    students, course_requests = parse_prefs(prefs, courses, times)

    # Step 3: Assign classes greedily
    roomRemCap = assign_classes(courses, rooms, times, students, course_requests)

    # Step 4: Enroll students
    SPV = enroll_students(courses, roomRemCap, students)

    # Step 5: Output results
    write_schedule(schedule, courses, course_requests, students, SPV)



if __name__ == "__main__":
    main()
