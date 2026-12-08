import csv

# These are the subjects and the file used to save student marks.
subjects = ["English", "Tamil", "Physics", "Chemistry", "Biology"]
file_name = "students.csv"

# Enter and save students until the user is finished.
while True:
   # Keep asking until a student name is entered.
    while True:
        name = input("Enter the student name: ")
        if name == "":
            print("Please enter student name to proceed")
        elif name.replace(" ", "").isalpha():
            break
        else:
            print("Please enter a name using letters only.")

    marks = []
    for subject in subjects:
        # Ask again until a valid mark is entered for this subject.
        while True:
            mark_text = input("Enter the " + subject + " mark: ")
            # Keep asking until a mark is entered.
            if mark_text == "":
                print("Please enter the " + subject + " mark")
                continue
           # Make sure the entered mark is a whole number.
            mark = int(mark_text)
            if 0 <= mark <= 100:
                marks.append(mark)
            else:
                print("Mark should be between 0 and 100.")
                continue
            break

    # Append this student to the CSV file, adding headings if it is empty.
    with open(file_name, "a", newline="") as file:
        writer = csv.writer(file)
        if file.tell() == 0:
            writer.writerow(["name"] + subjects)
        writer.writerow([name] + marks)

    if input("Add another student? (yes/no): ").lower() != "yes":
        break


# Read all saved records and display each student's marks and grade.
print("\nStudent results:")
with open(file_name, "r", newline="") as file:
    reader = csv.reader(file)
    next(reader)  # Skip the column headings.

    for row in reader:
        name = row[0]
        marks = [int(mark) for mark in row[1:]]
        total = sum(marks)
        percentage = total / 500 * 100

        if percentage >= 90:
            grade = "A"
        elif percentage >= 80:
            grade = "B"
        elif percentage >= 70:
            grade = "C"
        else:
            grade = "Fail"

        print("\nStudent:", name)
        for i in range(len(subjects)):
            print(subjects[i] + ":", marks[i])
        print("Total:", total, "/ 500")
        print("Percentage:", round(percentage, 1), "%")
        print("Grade:", grade)
