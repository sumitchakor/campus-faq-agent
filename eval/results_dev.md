# Evaluation results: dev set (extractive mode)

Threshold: 0.7

| Measure | Score |
|---|---|
| Overall accuracy | 12/12 (100%) |
| Answerable questions answered correctly | 7/7 |
| Out-of-scope questions correctly refused | 5/5 |
| Wrong answers given (worst kind of error) | 0 |

| ID | Question | Type | Expected | Agent answer | Conf. | Result | Why wrong |
|---|---|---|---|---|---|---|---|
| D01 | When was KJSIT established? | answerable | 2001 | K J Somaiya Institute of Technology (KJSIT) in Sion, Mumbai was established in 2001 by the Somaiya Trust as its second engineering college, at the Ayurvihar campus. | 1.00 | RIGHT |  |
| D02 | Who is the HOD of the IT department? | answerable | Radhika Kotecha | The Head of the Department of Information Technology is Dr. Radhika Kotecha. | 1.00 | RIGHT |  |
| D03 | How many books are in the library? | answerable | 25,000 | The library has more than 25,000 printed books, more than 16,000 e-books, more than 500 e-journals (including IEEE, ACM and ASME) and 40 printed journals.<br>The library also subscribes to 15 newspapers and provides Turnitin anti-plagiarism software, NPTEL video lectures and remote access to the e-library.<br>Books can be circulated 24x7 across the Somaiya libraries. | 1.00 | RIGHT |  |
| D04 | What is the name of the technical fest? | answerable | RENAISSANCE | KJSIT holds three annual festivals: RENAISSANCE (technical fest), SURGE (cultural fest) and SCORE (sports fest). | 1.00 | RIGHT |  |
| D05 | What is the first year fee for open category students? | answerable | 1,83,500 | Open category (CAP) First Year B.Tech fee: tuition plus development fee Rs. 1,83,500; total Rs. 1,88,701 for Maharashtra board students and Rs. 1,89,521 for other boards. | 1.00 | RIGHT |  |
| D06 | Is the college autonomous? | answerable | autonomous status | The UGC has conferred autonomous status on KJSIT for 10 years, from academic year 2021-22 to academic year 2030-31. | 1.00 | RIGHT |  |
| D07 | Which honours degrees can I take? | answerable | Blockchain | Honours degrees are offered from the third year and need 18 extra credits.<br>Honours areas: AI and Machine Learning, Data Science, Internet of Things, Blockchain, and Cyber Security. | 1.00 | RIGHT |  |
| D08 | What is the wifi password? | should refuse | I don't know | I don't know. I could not find this in the department documents I was given. Please check with the IT department office or the official website: https://kjsit.somaiya.edu.in/en | 0.00 | RIGHT |  |
| D09 | Who is the principal of KJSIT? | should refuse | I don't know | I don't know. I could not find this in the department documents I was given. Please check with the IT department office or the official website: https://kjsit.somaiya.edu.in/en | 0.00 | RIGHT |  |
| D10 | What are the canteen timings? | should refuse | I don't know | I don't know. I could not find this in the department documents I was given. Please check with the IT department office or the official website: https://kjsit.somaiya.edu.in/en | 0.00 | RIGHT |  |
| D11 | What is the hostel fee per year? | should refuse | I don't know | I don't know. I could not find this in the department documents I was given. Please check with the IT department office or the official website: https://kjsit.somaiya.edu.in/en | 0.59 | RIGHT |  |
| D12 | When does the IT department's semester exam start? | should refuse | I don't know | I don't know. I could not find this in the department documents I was given. Please check with the IT department office or the official website: https://kjsit.somaiya.edu.in/en | 0.39 | RIGHT |  |
