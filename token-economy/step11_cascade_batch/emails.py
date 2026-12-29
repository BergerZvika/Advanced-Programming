"""Twelve short student emails with the right label: the data of step 11."""
LABELS = ["extension", "grade", "technical", "other"]
EMAILS = [
    ("I was sick all week, can I get two more days for lab 4?", "extension"),
    ("My exam grade on the portal says 48 but I think question 3 was graded wrong.", "grade"),
    ("Docker says 'permission denied' when I run the lab setup script.", "technical"),
    ("Is there a lecture on the 25th? It's a holiday.", "other"),
    ("Could I submit the midterm project on Sunday instead of Thursday? My laptop died.", "extension"),
    ("Why did I get 70 on lab 2? The CI was green.", "grade"),
    ("git push is rejected with 'non-fast-forward', what do I do?", "technical"),
    ("Where can I find the slides of last week?", "other"),
    ("I need an extension for lab 5, I have reserve duty (miluim).", "extension"),
    ("The autograder crashes with a segmentation fault on my code but it works locally.", "technical"),
    ("Can you check my appeal? I asked about my grade two weeks ago.", "grade"),
    ("Thanks for the great course!", "other"),
]

# The same instructions in 11a and 11b: a fair comparison needs the same prompt.
INSTRUCTIONS = (f"You sort emails sent to the staff of a programming course. The labels are {LABELS}: "
                "'extension' asks for more time, 'grade' is about a grade or an appeal, 'technical' is a problem "
                "with tools or code, 'other' is everything else.")
