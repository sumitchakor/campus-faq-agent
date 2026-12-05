# Evaluation results: fresh set (extractive mode)

Threshold: 0.7

| Measure | Score |
|---|---|
| Overall accuracy | 8/10 (80%) |
| Answerable questions answered correctly | 4/6 |
| Out-of-scope questions correctly refused | 4/4 |
| Wrong answers given (worst kind of error) | 0 |

| ID | Question | Type | Expected | Agent answer | Conf. | Result | Why wrong |
|---|---|---|---|---|---|---|---|
| F01 | Which university awards the degree? | answerable | University of Mumbai | KJSIT is permanently affiliated to the University of Mumbai, which awards the degrees. | 1.00 | RIGHT |  |
| F02 | What is the SC/ST fee for direct second year? | answerable | 5,784 | SC/ST category (CAP) Direct Second Year fee: tuition plus development fee Rs. 0; total Rs. 5,784. | 1.00 | RIGHT |  |
| F03 | How many e-books does the library have? | answerable | 16,000 | I don't know. I could not find this in the department documents I was given. Please check with the IT department office or the official website: https://kjsit.somaiya.edu.in/en | 0.70 | WRONG | Refused a question the documents can answer |
| F04 | Which company gave the 13.8 LPA package? | answerable | IDFC First Bank | I don't know. I could not find this in the department documents I was given. Please check with the IT department office or the official website: https://kjsit.somaiya.edu.in/en | 0.54 | WRONG | Refused a question the documents can answer |
| F05 | Which labs are part of semester 3 and 4 in IT? | answerable | Java | Semesters III and IV: applied mathematics, logic design, data structures, databases, computer networks, operating systems, computer organization and automata theory, with labs in Java, Python, SQL and Unix. | 0.80 | RIGHT |  |
| F06 | Who led the BeliefSat team? | answerable | Umesh Shinde | Somaiya BeliefSat-0 is an amateur radio satellite built at KJSIT by the New Leap Lab team led by Dr. Umesh Shinde. | 1.00 | RIGHT |  |
| F07 | What is the dress code at KJSIT? | should refuse | I don't know | I don't know. I could not find this in the department documents I was given. Please check with the IT department office or the official website: https://kjsit.somaiya.edu.in/en | 0.39 | RIGHT |  |
| F08 | Who is the placement officer for the IT department? | should refuse | I don't know | I don't know. I could not find this in the department documents I was given. Please check with the IT department office or the official website: https://kjsit.somaiya.edu.in/en | 0.62 | RIGHT |  |
| F09 | How much is the bus fare to the campus? | should refuse | I don't know | I don't know. I could not find this in the department documents I was given. Please check with the IT department office or the official website: https://kjsit.somaiya.edu.in/en | 0.19 | RIGHT |  |
| F10 | When will the IT department's next hackathon be held? | should refuse | I don't know | I don't know. I could not find this in the department documents I was given. Please check with the IT department office or the official website: https://kjsit.somaiya.edu.in/en | 0.26 | RIGHT |  |
