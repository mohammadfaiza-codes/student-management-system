# User Guide: Student Management System

This guide explains how to use the system for each role. You do not need
to know any programming.

## Starting the program

1. Open a terminal (Command Prompt on Windows) in the project folder.
2. Type `python app.py` and press Enter. On Windows you may need
   `py app.py`.
3. The first time, the program creates its database and says
   `Demo database created`.
4. Type your username and press Enter, then your password. In a normal
   terminal, the password is not shown as you type.

To leave, choose `0. Log out`. Ctrl+C also exits safely at any time.

## Administrators

Menu: `1. List students | 2. Add student | 3. Update student |
4. Module report | 5. Unlock account | 0. Log out`

| Task | Steps |
|---|---|
| See all students | Choose 1. |
| Add a student | Choose 2, then type the ID (like `S010`), full name, course and email. |
| Change a name, course or email | Choose 3, type the student ID, then the new name, course and/or email. Press Enter on a blank line to keep the current value. |
| Module report | Choose 4 and type the module code (like `CS101`). The report is shown and saved as `report_CS101.csv`, which opens in Excel. |
| Unlock an account | Choose 5. The locked accounts are listed; type the username to unlock. The person can then log in again straight away. |

## Lecturers

Menu: `1. List students | 2. Record grade | 3. Module report | 0. Log out`

| Task | Steps |
|---|---|
| Record a mark | Choose 2, type the student ID, the module code and the mark (0 to 100, decimals allowed). |
| Correct a mark | Record it again for the same student and module; the new mark replaces the old one. |
| Module report | Choose 3 and type the module code. |

Module codes can be typed in lower case (`cs101` is saved as `CS101`).

## Students

Menu: `1. View my results | 0. Log out`

Choose 1 to see each module, your mark and Pass or Fail. The pass mark
is 40. You can only ever see your own results.

## Messages and what to do

| Message | Meaning | What to do |
|---|---|---|
| `Login failed: Invalid username or password` | The username or password is wrong. | Check Caps Lock and try again. After 3 wrong passwords the account locks. |
| `Account locked after too many failed attempts` | Three wrong passwords in a row. | Ask an administrator to unlock it (admin menu option 5). |
| `Error: Mark must be between 0 and 100` | The mark is out of range. | Type a number from 0 to 100. |
| `Error: Mark must be a number` | Letters were typed for the mark. | Type digits only, e.g. `65` or `65.5`. |
| `Error: Module code must look like CS101` | The code has spaces, symbols or is blank. | Use letters followed by digits, e.g. `CS101`, `MATH2001`. |
| `Error: Student ID must look like S001` | The ID format is wrong. | Use `S` followed by at least 3 digits. |
| `Error: Student S010 already exists` | That ID is taken. | Use a new ID, or choose Update instead. |
| `Error: No grades recorded for module CS101` | Nothing to report yet. | Record marks first, or check the code. |
| `Error: Permission denied: ...` | Your role cannot do this. | Ask a member of staff with the right role. |
| `Error: could not save the file` | The CSV file is open in Excel or the folder is read-only. | Close the file in Excel and try again. |
| `Error: cannot open database` | The database file is missing or blocked. | Run the program from the project folder, or check the file is not read-only. |

## Troubleshooting

- **`python` is not recognised (Windows):** use `py app.py`, or install
  Python 3.10+ from python.org and tick "Add to PATH".
- **Start again with fresh demo data:** close the program, delete
  `sms.db` and run `python app.py` again. This deletes all records.
- **Where is my report?** In the same folder as `app.py`, named
  `report_<MODULE>.csv`.
