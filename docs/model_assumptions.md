# Model Assumptions

## 1. Purpose

Simplifying assumptions make the faculty easier to represent and simulate. They give the group clear rules to use in the model.

## 2. Main assumptions

- The simulated working day runs from 07:30 to 18:00.
- The faculty has 1,200 enrolled students and 80 teachers.
- Students can leave the faculty and return later in the day.
- Because students can return, the total number of entrance-arrival events can be greater than 1,200; it does not mean that more than 1,200 different students attended.
- Moving between facilities inside the faculty is an internal movement, not a new entrance arrival.
- Student movements into the cafeteria and computer laboratories follow a Markov chain with a 30-minute interval.
- Rooms and facilities use the fixed capacities shown below.
- Printer jobs arrive independently at 0.4 jobs per minute.
- The model includes service queues where required by the project.

## 3. Default capacities

| Resource | Capacity |
|---|---|
| Amphitheaters | 4 × 200 seats |
| Classrooms | 12 × 40 seats |
| Computer laboratories | 3 × 30 computers |
| Library | 80 seats |
| Cafeteria | 3 counters |
| Printing service | 1 printer |

Other numerical defaults, such as arrival rates and service times, are listed in `data/raw/faculty_default_data.csv`. These are defaults, not actual campus measurements.

## 4. Sources of values

- **DEFAULT** means a value provided by the project guide or the default data file.
- **MEASURED** means a value collected through actual observations at the university. No actual campus measurements are included in the current repository.
- **ASSUMED** means a value chosen by the group when no official or measured value is available.

Synthetic data are not real measurements and must not be labelled **MEASURED**.

## 5. Points to confirm

- **TO CONFIRM:** Exact class schedules and room assignments.
- **TO CONFIRM:** Student movement probabilities between facilities.
- **TO CONFIRM:** Teacher arrival and departure behavior.
- **TO CONFIRM:** Queue management rules for the cafeteria and printing service.
- **TO CONFIRM:** Facility failure and maintenance behavior.
- **TO CONFIRM:** How the cafeteria default arrival rates relate to the 30-minute Markov-chain movement model. The default rates remain 2 students per minute during 11:30-13:30 and 0.3 students per minute outside 11:30-13:30.
## 6. References

- `WEEK01/description.md` — Project description and modeling requirements.
- `data/raw/faculty_default_data.csv` — Default numerical values.
- `data/raw/measurement_template.csv` — Template for future campus observations.
- `diagrams/WEEK1/` — Week 1 system diagrams.
