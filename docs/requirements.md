# Requirements Specification - Student Management System

| ID | Requirement | Type | Priority |
|----|-------------|------|----------|
| FR01 | Users shall log in with a username and password; the system shall identify their role. | Functional | High |
| FR02 | Administrators shall add, update and list student profiles (ID, name, course, email). | Functional | High |
| FR03 | Lecturers shall record a mark (0-100) for a student on a module, and correct it if needed. | Functional | High |
| FR04 | Students shall view their own module marks with Pass/Fail (pass mark 40), and no one else's. | Functional | High |
| FR05 | Lecturers and administrators shall generate a module report (students, average, pass rate, highest, lowest) and save it as CSV. | Functional | Medium |
| FR06 | The system shall show each role only the menu options it is allowed to use, and block any other action. | Functional | High |
| NFR01 | Passwords shall be stored only as salted hashes (PBKDF2-SHA256); an account shall lock after 3 failed logins. | Non-functional (Security) | High |
| NFR02 | A module report on 1,000 grades shall be produced in under 2 seconds. | Non-functional (Performance) | Medium |
| NFR03 | Menus shall be numbered and every error shall be shown as a clear message, never a crash. | Non-functional (Usability) | Medium |
| NFR04 | Invalid data (bad IDs, emails, marks outside 0-100, duplicate IDs) shall be rejected before it is saved. | Non-functional (Data integrity) | High |
| NFR05 | The code shall be organised in separate layers (interface, logic, data) and covered by unit tests. | Non-functional (Maintainability) | Medium |
