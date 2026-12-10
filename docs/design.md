# Solution Design - Student Management System

## Flowchart

![Flowchart](flowchart.png)

## Architecture

![Architecture](architecture.png)

Three layers: presentation (app.py) -> application logic (auth, students, grades, reports) -> data (database.py, SQLite). Every logic module checks permissions through auth.require() before touching data.

## Pseudocode

```
START
    OPEN database (create tables and demo data if new)
    INPUT username
    INPUT password
    FIND user with this username
    IF user not found THEN
        DISPLAY "Invalid username or password"
        STOP
    END IF
    IF account is locked THEN
        DISPLAY "Account locked - contact an administrator"
        STOP
    END IF
    HASH password with the user's salt
    IF hash does not match stored hash THEN
        ADD 1 TO failed_attempts
        IF failed_attempts >= 3 THEN
            LOCK account
        END IF
        DISPLAY "Invalid username or password"
        STOP
    END IF
    SET failed_attempts TO 0
    DISPLAY "Welcome" and the menu for the user's role

    REPEAT
        INPUT choice
        IF choice = "Log out" THEN
            DISPLAY "Logged out"
            STOP
        END IF
        IF the user's role is NOT allowed this action THEN
            DISPLAY "Permission denied"
        ELSE
            INPUT the details for the action
            IF the details are invalid THEN
                DISPLAY the validation error
            ELSE
                PERFORM action    (list/add/update student, record grade,
                                   view own results, or generate report)
                DISPLAY the result
            END IF
        END IF
    UNTIL the user logs out
END
```
