# Week 1 – System Description

## 1. Project Overview

The objective of this project is to model and simulate the daily operation of a university faculty. The system represents the movement of students and teachers between different facilities, including classrooms, amphitheaters, computer laboratories, the library, cafeteria, and printing service.
The simulation covers one working day, from 7:30 AM to 6:00 PM.

## 2. Entities

Entities are the elements that move through and interact with the system.

The main entities are:

- **Students:** 1,200 enrolled students who arrive at the faculty and use its different facilities.
- **Teachers:** 80 teachers who participate in teaching sessions and use the faculty facilities.

## 3. Resources

Resources are the facilities and services used by the entities.

| Resource | Quantity | Capacity |
|---|---:|---:|
| Amphitheaters | 4 | 200 seats each |
| Classrooms | 12 | 40 seats each |
| Computer laboratories | 3 | 30 computers each |
| Library | 1 | 80 seats |
| Cafeteria | 1 | 3 counters |
| Printing service | 1 | 1 printer |

## 4. Events

Events are occurrences that change the state of the system.

The main events include:

- Student arrival at the faculty.
- Teacher arrival at the faculty.
- Start of a teaching session.
- End of a teaching session.
- Student arrival at a service.
- Start and end of a service.
- Student departure from the faculty.
- Resource failure or maintenance.

## 5. State Variables

State variables describe the current condition of the system.

The main state variables are:

- Number of students currently present in the faculty.
- Number of teachers currently present.
- Number of occupied and available classrooms.
- Number of occupied computers in each laboratory.
- Number of students waiting at the cafeteria.
- Number of jobs waiting at the printing service.
- Number of available seats in the library.

## 6. System Classification

The faculty system is classified according to three characteristics:

### 6.1 Dynamic System

The system is dynamic because its state changes over time as students and teachers arrive, use facilities, and leave the faculty.

### 6.2 Stochastic System

The system is stochastic because student arrivals, service times, and movements involve randomness and cannot be predicted exactly.

### 6.3 Hybrid System

The system is hybrid because it combines:

- Discrete events, such as student arrivals, departures, and class starts.
- Continuous variables, such as CO2 concentration in classrooms, which changes over time.

## 7. Conclusion

This system description defines the main entities, resources, events, and state variables of the faculty. It provides the foundation for developing the analytical models and simulation in the following weeks.
