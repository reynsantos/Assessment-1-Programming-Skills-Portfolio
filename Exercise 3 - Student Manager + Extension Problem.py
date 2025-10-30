import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

FILENAME = "studentMarks.txt"

# ------------------ DATA LAYER ------------------
def load_data(filename):
    students_local = [] # initialize list to store student data
    try:
        with open(filename, 'r', encoding='utf-8') as f: # open file for reading
            header = f.readline() # read the first line to get number of students
            try:
                n = int(header.strip()) # try to convert the first line into an integer (number of students)
            except:
                n = 0 # if conversion fails, assume no students
            for _ in range(n): # loop to read each student's data
                line = f.readline() # read each student's line
                if not line: # if no more lines, break the loop
                    break
                parts = [p.strip() for p in line.strip().split(',')] # split the line by commas and strip spaces
                if len(parts) != 6: # if data is malformed (not exactly 6 parts), skip
                    continue
                code, name = parts[0], parts[1] # first two parts are student code and name
                try:
                    m1, m2, m3 = int(parts[2]), int(parts[3]), int(parts[4]) # convert marks to integers
                    exam = int(parts[5]) # convert exam mark to integer
                except:
                    continue # if conversion fails, skip this student
                students_local.append({
                    "code": code, # student code
                    "name": name, # student name
                    "marks": [m1, m2, m3], # list of coursework marks
                    "exam": exam # exam mark
                })
    except FileNotFoundError: # if the file is not found, show an error message
        messagebox.showerror("Error", f"{filename} not found.")
    return students_local # return the list of student data

def save_data(studs):
    with open(FILENAME, "w", encoding='utf-8') as f: # open file for writing
        f.write(str(len(studs)) + "\n") # write the number of students
        for s in studs: # loop through all students
            f.write(f"{s['code']},{s['name']},{s['marks'][0]},{s['marks'][1]},{s['marks'][2]},{s['exam']}\n") # write each student's data

def reload_students():
    global students # declare global variable to hold student data
    students = load_data(FILENAME) # reload the student data from file
    refresh_dropdown() # update the dropdown with the new data

def validate_marks(marks_list):
    # coursework out of 20, exam out of 100
    if len(marks_list) != 3: return False # there should be exactly 3 coursework marks
    if any((m < 0 or m > 20) for m in marks_list): return False # marks should be between 0 and 20
    return True

def validate_exam(ex):
    return 0 <= ex <= 100 # exam mark should be between 0 and 100

def find_by_code(code):
    code = code.strip() # remove any leading/trailing spaces from the code
    return next((s for s in students if s['code'] == code), None) # find student by code

def find_by_name(name):
    lname = name.strip().lower() # convert name to lowercase and remove spaces
    return next((s for s in students if s['name'].strip().lower() == lname), None) # find student by name (case-insensitive)

def total_marks(s):
    return sum(s['marks']) + s['exam'] # calculate total marks by summing coursework marks and exam mark

def calc_student(s):
    cw = sum(s['marks']) # sum the coursework marks
    ex = s['exam'] # get the exam mark
    tot = cw + ex # total marks
    pct = (tot / 160) * 100 # calculate percentage (out of 160)
    if pct >= 70: g = 'A' # assign grade based on percentage
    elif pct >= 60: g = 'B'
    elif pct >= 50: g = 'C'
    elif pct >= 40: g = 'D'
    else: g = 'F'
    return cw, ex, pct, g # return coursework total, exam mark, percentage, and grade

# ------------------ UI HELPERS ------------------
def clear_output():
    text_output.delete("1.0", tk.END) # clear the text output area

def print_student(s):
    cw, ex, pct, g = calc_student(s) # calculate student's marks and grade
    text_output.insert(tk.END, f"Name: {s['name']}\n") # print student's name
    text_output.insert(tk.END, f"Number: {s['code']}\n") # print student's code
    text_output.insert(tk.END, f"Coursework Total: {cw}\nExam Mark: {ex}\n") # print coursework and exam marks
    text_output.insert(tk.END, f"Overall Percentage: {pct:.2f}%\nGrade: {g}\n") # print percentage and grade
    text_output.insert(tk.END, "-"*40 + "\n") # separator line

def refresh_dropdown():
    combo['values'] = [s['name'] for s in students] # update dropdown with student names

def confirm(title, msg):
    return messagebox.askyesno(title, msg) # show a confirmation dialog

# ------------------ FEATURES ------------------
def view_all():
    clear_output() # clear the output area
    if not students: # check if no students exist
        text_output.insert(tk.END, "No records.\n"); return # print message if no students
    total_pct = 0 # variable to calculate the total percentage
    for s in students: # loop through each student
        _, _, pct, _ = calc_student(s) # get percentage for each student
        total_pct += pct # accumulate the total percentage
        print_student(s) # print student details
    avg = total_pct / len(students) # calculate the average percentage
    text_output.insert(tk.END, f"Total Students: {len(students)}\nAverage Percentage: {avg:.2f}%\n") # print total students and average

def view_one():
    name = selected_student.get().strip() # get selected student name
    clear_output() # clear the output area
    if not name: # check if no name selected
        text_output.insert(tk.END, "Select a student from the dropdown.\n"); return # prompt to select a student
    s = find_by_name(name) # find student by name
    if not s: # check if student is found
        text_output.insert(tk.END, "Student not found.\n"); return # print error if student is not found
    print_student(s) # print the student details

def show_highest():
    clear_output() # clear the output area
    if not students: return # check if there are no students
    s = max(students, key=total_marks) # find student with highest total marks
    print_student(s) # print the highest student's details

def show_lowest():
    clear_output() # clear the output area
    if not students: return # check if there are no students
    s = min(students, key=total_marks) # find student with lowest total marks
    print_student(s) # print the lowest student's details

def sort_records():
    if not students: return # check if there are no students
    if ascending_var.get(): # check if ascending sort is selected
        asc = True
    else:
        asc = False

    students.sort(key=total_marks, reverse=not asc) # sort students by total marks
    save_data(students) # save the sorted data to file
    reload_students() # reload the sorted students
    clear_output() # clear the output area
    for s in students: # print sorted students
        print_student(s)

# ------------------ Add Student Record ------------------
def add_record():
    try:
        code = simpledialog.askstring("Add Student", "Enter student code (1000-9999):", parent=root) # ask for student code
        if code is None: return # return if no input
        code = code.strip() # remove any extra spaces
        if not code.isdigit() or not (1000 <= int(code) <= 9999): # validate code
            messagebox.showerror("Error", "Code must be a number 1000–9999."); return
        if find_by_code(code): # check if student code already exists
            messagebox.showerror("Error", "A student with this code already exists."); return

        name = simpledialog.askstring("Add Student", "Enter student name:", parent=root) # ask for student name
        if name is None or not name.strip(): # check if name is empty
            messagebox.showerror("Error", "Name cannot be empty."); return
        name = name.strip() # remove extra spaces

        marks_str = simpledialog.askstring("Add Student", "Enter 3 coursework marks (0-20), comma-separated:\nExample: 10,18,15", parent=root) # ask for coursework marks
        if marks_str is None: return # return if no input
        try:
            marks = [int(x.strip()) for x in marks_str.split(',')] # convert marks to integers
        except:
            messagebox.showerror("Error", "Marks must be integers like: 10,18,15"); return
        if not validate_marks(marks): # validate marks
            messagebox.showerror("Error", "Each coursework mark must be 0–20 and there must be exactly 3."); return

        exam_str = simpledialog.askstring("Add Student", "Enter exam mark (0–100):", parent=root) # ask for exam mark
        if exam_str is None: return # return if no input
        try:
            exam = int(exam_str.strip()) # convert exam mark to integer
        except:
            messagebox.showerror("Error", "Exam must be an integer 0–100."); return
        if not validate_exam(exam): # validate exam mark
            messagebox.showerror("Error", "Exam must be 0–100."); return

        students.append({"code": code, "name": name, "marks": marks, "exam": exam}) # add student to list
        save_data(students) # save data to file
        reload_students() # reload students
        messagebox.showinfo("Success", f"Added {name} ({code}).") # show success message
    except Exception as e:
        messagebox.showerror("Error", f"Add failed:\n{e}") # handle exceptions

# ------------------ Delete Student Record ------------------
def delete_record():
    code = simpledialog.askstring("Delete Student", "Enter student code to delete (leave blank to use dropdown selection):") # ask for code
    if code is None:  # cancel
        return
    code = code.strip() # remove extra spaces

    target = None
    by = ""
    if code: # if code is provided, delete by code
        target = find_by_code(code)
        by = f"code {code}"
    else: # if code is not provided, delete by dropdown selection
        name = selected_student.get().strip()
        if not name:
            messagebox.showerror("Error", "No code entered and no student selected from dropdown.") # handle no input
            return
        target = find_by_name(name)
        by = f"name '{name}'"

    if not target: # if student is not found, show error
        messagebox.showerror("Error", f"No student found for {by}.")
        return

    if not confirm("Confirm Delete", f"Delete {target['name']} ({target['code']})?"): # confirm deletion
        return

    kept = [s for s in students if s is not target] # filter out the student to delete
    save_data(kept) # save updated data
    reload_students() # reload students
    selected_student.set("")  # clear selection
    clear_output() # clear output
    text_output.insert(tk.END, f"Deleted {target['name']} ({target['code']}).\n") # show deletion message

# ------------------ Update Student Record ------------------
def update_record():
    code = simpledialog.askstring("Update Student", "Enter student code to update (or leave blank to use dropdown selection):", parent=root) # ask for code
    if code is None: return # return if no input
    code = code.strip() # remove extra spaces

    s = find_by_code(code) if code else find_by_name(selected_student.get().strip()) # find student by code or name
    if not s:
        messagebox.showerror("Error", "Student not found (by code or dropdown).") # show error if student not found
        return

    field = simpledialog.askstring("Update Field", "What do you want to update? (name / marks / exam)", parent=root) # ask what to update
    if field is None: return # return if no input
    field = field.strip().lower() # process input field

    if field == "name": # update name
        new_name = simpledialog.askstring("Update Name", "Enter new name:", parent=root)
        if new_name is None or not new_name.strip(): # check for valid name input
            messagebox.showerror("Error", "Name cannot be empty."); return
        s['name'] = new_name.strip() # update name

    elif field == "marks": # update marks
        marks_str = simpledialog.askstring("Update Marks", "Enter 3 coursework marks (0–20), comma-separated:", parent=root)
        if marks_str is None: return # return if no input
        try:
            marks = [int(x.strip()) for x in marks_str.split(',')] # convert marks to integers
        except:
            messagebox.showerror("Error", "Marks must be integers like: 10,18,15"); return
        if not validate_marks(marks): # validate marks
            messagebox.showerror("Error", "Each coursework mark must be 0–20 and there must be exactly 3."); return
        s['marks'] = marks # update marks

    elif field == "exam": # update exam
        ex_str = simpledialog.askstring("Update Exam", "Enter new exam mark (0–100):", parent=root)
        if ex_str is None: return # return if no input
        try:
            ex = int(ex_str.strip()) # convert exam mark to integer
        except:
            messagebox.showerror("Error", "Exam must be an integer 0–100."); return
        if not validate_exam(ex): # validate exam mark
            messagebox.showerror("Error", "Exam must be 0–100."); return
        s['exam'] = ex # update exam mark

    else:
        messagebox.showerror("Error", "Invalid field. Use: name, marks, or exam.") # show error for invalid field
        return

    save_data(students) # save updated data
    reload_students() # reload students
    messagebox.showinfo("Updated", "Record updated successfully.") # show success message

# ------------------ GUI ------------------
students = load_data(FILENAME)

root = tk.Tk()
root.title("Student Manager")

menu_frame = tk.Frame(root, bg="#dfeef3", padx=10, pady=10)
menu_frame.pack(fill=tk.X, padx=10, pady=10)

btns = [
    ("View All Student Records", view_all),
    ("Show Highest Score",       show_highest),
    ("Show Lowest Score",        show_lowest),
    ("Sort Student Records",     sort_records),
    ("Add Student Record",       add_record),
    ("Delete Student Record",    delete_record),
    ("Update Student Record",    update_record),
]

for i, (label, cmd) in enumerate(btns):
    tk.Button(menu_frame, text=label, width=25, command=cmd).grid(row=i//3, column=i%3, padx=8, pady=6)

# Create checkbox for ascending/descending sort
ascending_var = tk.BooleanVar()
ascending_var.set(True)  # Default to ascending

sort_checkbutton = tk.Checkbutton(menu_frame, text="Sort Ascending", variable=ascending_var)
sort_checkbutton.grid(row=4, column=0, columnspan=3, pady=10)

lab = tk.Label(menu_frame, text="View Individual Student Record:", bg="#dfeef3")
lab.grid(row=3, column=0, padx=8, pady=6)

selected_student = tk.StringVar()
combo = ttk.Combobox(menu_frame, textvariable=selected_student, values=[s['name'] for s in students], width=30, state="readonly")
combo.grid(row=3, column=1, padx=8, pady=6)
tk.Button(menu_frame, text="View Record", width=15, command=view_one).grid(row=3, column=2, padx=8, pady=6)

text_output = tk.Text(root, width=92, height=26)
text_output.pack(padx=10, pady=10)

root.mainloop()
