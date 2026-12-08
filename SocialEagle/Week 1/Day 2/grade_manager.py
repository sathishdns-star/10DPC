# grade_manager.py
# Stores student marks, works out each student's grade, and prints a results table.
# Runs in the terminal with: python grade_manager.py  (Python 3 only, nothing to install)

# ---- Constants: the valid mark range, kept in one place so it is easy to change ----
MIN_MARK = 0      # lowest mark allowed
MAX_MARK = 100    # highest mark allowed

# The text shown once at start-up, listing the menu commands.
MENU_TEXT = """
Menu:
  add   - add a student
  show  - show the results table, average, highest and lowest
  quit  - exit
"""


def get_grade(mark):
    """Turn a numeric mark into a letter grade (A to E).
    Boundaries are inclusive: exactly 90 is an A, exactly 80 is a B, and so on."""
    if mark >= 90:        # 90 to 100
        return "A"
    elif mark >= 80:      # 80 to 89.x
        return "B"
    elif mark >= 70:      # 70 to 79.x
        return "C"
    elif mark >= 60:      # 60 to 69.x
        return "D"
    else:                 # anything below 60
        return "E"


def read_mark():
    """Keep asking until the user types a valid mark from 0 to 100.
    Returns the mark as a number, or None if the user presses Enter on an empty line."""
    while True:  # repeat until we get a valid mark or the user cancels
        # Ask for the mark and remove spaces from both ends of what was typed.
        text = input(f"Mark ({MIN_MARK}-{MAX_MARK}, blank to cancel): ").strip()

        if text == "":           # the user just pressed Enter: cancel
            return None

        try:
            mark = float(text)   # convert the text to a number; accepts 92 and 89.5
        except ValueError:       # the text was not a number, e.g. "abc"
            print(f"  '{text}' is not a number. Try again.")
            continue             # go back to the top of the loop and ask again

        # Check the range. It is written as "is it inside?" rather than "is it outside?"
        # so that nan (which fails every comparison) is rejected as well.
        if not (MIN_MARK <= mark <= MAX_MARK):
            print(f"  {text} is out of range. Marks must be {MIN_MARK} to {MAX_MARK}.")
            continue             # ask again

        return mark              # the mark is valid, so hand it back to the caller


def add_student(students):
    """Ask for a student's name and mark, then store the student in the dictionary.

    students is a dictionary where:
      key   = the name in lowercase with spaces removed from the ends, so
              'Priya' and ' priya ' count as the same student
      value = a tuple (display name, mark), e.g. ("Priya", 92.0)
    Because the key is the name, a duplicate name is found instantly and cannot be stored twice.
    """
    # Ask for the name and remove spaces from both ends.
    name = input("Student name (blank to cancel): ").strip()
    if name == "":           # empty name: cancel and go back to the menu
        print("  Cancelled.")
        return

    # Make a lookup key that ignores capitals and surrounding spaces.
    key = name.casefold()
    if key in students:      # this student is already stored
        existing_name = students[key][0]   # index 0 of the tuple is the display name
        print(f"  A student called '{existing_name}' is already in the list. Names must be unique.")
        return               # do not store the duplicate

    mark = read_mark()       # ask for a valid mark (or None if cancelled)
    if mark is None:         # the user cancelled while entering the mark
        print("  Cancelled.")
        return

    # Store the student. The key is the lookup name, the value is (name, mark).
    students[key] = (name, mark)
    # Confirm to the user, showing the mark and its grade. {mark:g} drops a trailing .0.
    print(f"  Added {name}: {mark:g} ({get_grade(mark)})")


def show_results(students):
    """Print a neatly aligned table of all students, then the average, highest and lowest mark."""
    if not students:         # the dictionary is empty
        print("  No students yet. Add some first.")
        return

    # Get all (name, mark) pairs in the order they were added.
    rows = list(students.values())

    # Work out how wide the Name column must be: the longest name, or the word "Name" if longer.
    name_width = max(len("Name"), max(len(name) for name, _ in rows))

    # Print a blank line, then the header row. The < and > symbols set left or right alignment.
    print()
    print(f"{'Name':<{name_width}}  {'Mark':>6}  {'Grade':>5}")
    print("-" * (name_width + 15))   # a dashed line under the header, as wide as the table

    marks = []               # collect every mark here so we can work out statistics later
    for name, mark in rows:  # go through each student in turn
        # Print one row. {mark:>6g} shows 92.0 as 92 and 89.5 as 89.5.
        print(f"{name:<{name_width}}  {mark:>6g}  {get_grade(mark):>5}")
        marks.append(mark)   # remember this mark for the statistics

    # Work out the statistics from the collected marks.
    average = sum(marks) / len(marks)   # total of the marks divided by how many there are
    print("-" * (name_width + 15))      # a dashed line under the table
    # Print the summary. {average:.1f} rounds to one decimal place, e.g. 76.33 becomes 76.3.
    print(f"Average: {average:.1f}   Highest: {max(marks):g}   Lowest: {min(marks):g}")


def main():
    """The program's starting point: creates the storage and runs the menu loop."""
    students = {}                    # the empty storage for all students, filled while the program runs
    print("Student Grade Manager")   # a title line
    print(MENU_TEXT)                 # show the menu once at the start

    try:
        while True:  # keep showing the menu until the user chooses quit
            # Ask for a command. strip() removes spaces; lower() makes "ADD" and "add" the same.
            choice = input("Choose add / show / quit: ").strip().lower()

            if choice == "add":          # run the add-student function
                add_student(students)
            elif choice == "show":       # print the results table and statistics
                show_results(students)
            elif choice == "quit":       # say goodbye and leave the loop
                print("Goodbye!")
                break
            else:                        # anything else is not a valid command
                print(f"  '{choice}' is not an option. Type add, show or quit.")
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C or Ctrl+D (end of input) should exit cleanly, not show a traceback.
        print("\nGoodbye!")


# This line means "run main() only when this file is started directly,"
# not when another program imports it.
if __name__ == "__main__":
    main()
