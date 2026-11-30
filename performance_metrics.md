# Week 1 – Study Questions and Performance Metrics

## 1. Questions of the Study and Corresponding Performance Metrics

The following table presents the main questions of the study and the performance metrics used to answer them.

| Questions of the Study | Performance Metrics |
|---|---|
| How many students are present in the faculty, hour by hour? | Number of people present |
| What is the occupation rate of each type of room? | Occupation rate (%) |
| How long do students wait at the cafeteria? | Average waiting time |
| How long do students wait for a free computer in the laboratories? | Average waiting time |
| How long do students wait at the printing service? | Average waiting time |
| How crowded are the cafeteria and printing service? | Average queue length |
| What is the probability that a student or request cannot access a service because it is full? | Loss probability |
| Are the available resources sufficient to satisfy students' demand? | Occupation rate, average waiting time, queue length and loss probability |

## 2. Description of Performance Metrics

### 2.1 Occupation Rate

The occupation rate measures the percentage of a resource's total capacity that is currently being used.

It can be used to evaluate the utilization of classrooms, amphitheaters, computer laboratories and library seats.

**Formula:**

Occupation Rate (%) = (Number of occupied places / Total capacity) × 100

A high occupation rate indicates that a resource is heavily used, while a low occupation rate indicates that some capacity remains unused.

### 2.2 Average Waiting Time

Average waiting time measures the time students spend waiting before receiving a service.

It is particularly important for the cafeteria, printing service and free-access computer laboratories.

**Formula:**

Average Waiting Time = Total Waiting Time / Number of Students Served

A high average waiting time indicates that the service may not have sufficient capacity to satisfy demand.

### 2.3 Average Queue Length

Average queue length represents the average number of students or requests waiting for a service during a given period.

It is used to evaluate congestion, particularly at the cafeteria and printing service.

A long queue indicates that demand may exceed the available service capacity.

### 2.4 Loss Probability

Loss probability measures the probability that a student or request is rejected because the service has reached its maximum capacity.

This metric is particularly relevant to the printing service, which has a maximum capacity of 10 jobs waiting or in service.

A high loss probability indicates that the service cannot accommodate all incoming requests.

**Formula:**

Loss Probability = Number of rejected requests / Total number of incoming requests

### 2.5 Number of People Present

This metric represents the number of students and teachers currently inside the faculty at a given moment.

It allows us to observe how the population of the faculty changes throughout the working day and identify periods of high attendance.

## 3. Importance of the Selected Metrics

These performance metrics provide a way to evaluate the efficiency of the faculty system.

- Occupation rate helps identify underused or saturated resources.
- Average waiting time helps evaluate the quality and efficiency of services.
- Average queue length helps identify congestion.
- Loss probability helps evaluate whether service capacities are sufficient.
- Number of people present helps understand the evolution of the faculty population throughout the day.

## 4. Conclusion

The selected study questions and performance metrics provide the necessary indicators to evaluate the operation of the faculty. They will be used in the following stages of the project to analyze the system, develop analytical models, build the simulation, and compare different scenarios in order to propose improvements to the faculty's facilities and services.
