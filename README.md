# Event Driven Simulation

## <u>Project Overview</u>
This project implements an event-driven simulation comparing two bank queueing
systems:
- **Queue Regime 1**: Single queue serving all tellers
- **Queue Regime 2**: Separate queues for each tellers


## <u>Program Structure</u> 
Divided into four Python files, which are as follows:

- **``qSim.py``**
    - Handles command-line parameters
    - Runs the simulations and gathers the required data
    - Displays the gathered data for each queueing regime 

- **``EventQueue.py``**
    - Implements the event queue using a linked list
    - Inserts events in chronological order ( ``insert_by_time()`` )
    - Members of the event queue may be customer events or teller events

- **``TellerQueue.py``**
    - Implements individual teller queue using a linked list
    - Generates random idle time in the range of 1–150 seconds 
    - Generates random service time for each customer ( ``generate_random_service_time(self, average_service_time)`` ) 
  
- **``CustomerNode.py``**
    - Provides a customer data structure
    - Stores customer arrival time, service start time, and service end time
    - Provides service duration( ``service_duration(self)``) and total time spent in the bank( ``total_time_in_bank(self)`` ) statistics


## <u>How to Run the Program</u>
```c
python qSim.py customers tellers simulationTime averageServiceTime
```
### Parameters
- ``customers``: Number of customers to generate (e.g., 100)
- ``tellers``: Number of bank tellers (e.g,. 4)
- ``simulation_time``: Total simulation duration in minutes (e.g., 60)
- ``avg_service_time``: Average service time per customer in minutes (e.g., 2.3)

## <u>Sample Output</u> 
### 1. python qSim.py 100 4 60 2.3
```c
BANK SIMULATION
Parameters: 100 customers, 4 tellers
Simulation time: 60.0 min, Avg service: 2.3 min

Customer arrival times:
  Customer arrived at 1.39
  Customer arrived at 1.54
  Customer arrived at 2.65
  Customer arrived at 3.28
  Customer arrived at 4.48
  ... and 95 more customers

SINGLE QUEUE RESULTS
Total customers served: 84/100
Total time required to serve all customers: 58.49 minutes
Number of tellers and type of queuing: 4 tellers, Common Queue
Average wait time: 2.64 minutes
Average service time: 2.36 minutes
Average total time in bank: 5.00 minutes
Standard deviation of total time: 3.08 minutes
Maximum wait time: 8.09 minutes
Total teller service time: 210.58 minutes
Total teller idle time: 28.24 minutes

MULTIPLE QUEUES RESULTS
Total customers served: 92/100
Total time required to serve all customers: 58.32 minutes
Number of tellers and type of queuing: 4 tellers, Multiple Queues
Average wait time: 1.75 minutes
Average service time: 2.10 minutes
Average total time in bank: 3.85 minutes
Standard deviation of total time: 2.22 minutes
Maximum wait time: 7.71 minutes
Total teller service time: 206.03 minutes
Total teller idle time: 31.07 minutes
```

***

### 2. python qSim.py 100 10 60 2.5
```c
BANK SIMULATION
Parameters: 100 customers, 10 tellers
Simulation time: 60.0 min, Avg service: 2.5 min

Customer arrival times:
  Customer arrived at 3.31
  Customer arrived at 3.4
  Customer arrived at 4.31
  Customer arrived at 5.27
  Customer arrived at 6.5
  ... and 95 more customers

SINGLE QUEUE RESULTS
Total customers served: 97/100
Total time required to serve all customers: 56.53 minutes
Number of tellers and type of queuing: 10 tellers, Common Queue
Average wait time: 0.01 minutes
Average service time: 2.61 minutes
Average total time in bank: 2.61 minutes
Standard deviation of total time: 1.48 minutes
Maximum wait time: 0.44 minutes
Total teller service time: 263.66 minutes
Total teller idle time: 256.46 minutes

MULTIPLE QUEUES RESULTS
Total customers served: 97/100
Total time required to serve all customers: 56.69 minutes
Number of tellers and type of queuing: 10 tellers, Multiple Queues
Average wait time: 0.26 minutes
Average service time: 2.49 minutes
Average total time in bank: 2.76 minutes
Standard deviation of total time: 1.70 minutes
Maximum wait time: 3.74 minutes
Total teller service time: 251.94 minutes
Total teller idle time: 314.36 minutes
```

***

### 3. python qSim.py 200 5 60 1.5
```c
BANK SIMULATION
Parameters: 200 customers, 5 tellers
Simulation time: 60.0 min, Avg service: 1.5 min

Customer arrival times:
  Customer arrived at 0.04
  Customer arrived at 0.59
  Customer arrived at 0.76
  Customer arrived at 0.94
  Customer arrived at 1.98
  ... and 195 more customers

SINGLE QUEUE RESULTS
Total customers served: 186/200
Total time required to serve all customers: 59.57 minutes
Number of tellers and type of queuing: 5 tellers, Common Queue
Average wait time: 1.97 minutes
Average service time: 1.51 minutes
Average total time in bank: 3.47 minutes
Standard deviation of total time: 1.43 minutes
Maximum wait time: 4.03 minutes
Total teller service time: 291.90 minutes
Total teller idle time: 8.10 minutes

MULTIPLE QUEUES RESULTS
Total customers served: 179/200
Total time required to serve all customers: 59.90 minutes
Number of tellers and type of queuing: 5 tellers, Multiple Queues
Average wait time: 2.88 minutes
Average service time: 1.57 minutes
Average total time in bank: 4.45 minutes
Standard deviation of total time: 2.23 minutes
Maximum wait time: 9.78 minutes
Total teller service time: 290.71 minutes
Total teller idle time: 7.85 minutes
```


## <u>Challenges and Fixes</u>
1. **Incorrect Waiting Time Calculations**
    - **Problem:** The initial implementation of ``waiting_time()`` calculated service duration (``self.service_end_time - self.service_start_time``) instead of the actual wait time.
    - **Solution:** Updated the method to calculate ``service_start_time - arrival_time`` for an accurate wait time measurement.

2. **Infinite Idle Event Loop**
    - **Problem:** Tellers were scheduling idle events that continued indefinitely, effectively creating an infinite loop.
    - **Solution:** Idle time is now calculated at the end of the simulation as ``simulation_time - service_time``.

3. **Improving Event Queue Efficiency**
    - **Problem:** Initially, the event queue inserted elements without maintaining chronological order. Dequeue operations would result in an ``O(n)`` complexity (where n is the length of the event queue), which made the program run significantly slower.
    - **Solution:** Events are now inserted in chronological order, with later events added to the rear as they occur. This optimization reduces the dequeue operation complexity from ``O(n)`` to ``O(1)``.



## <u>Results Analysis</u> 
- ### Single Queue
    - **Efficient at High Customer Volumes:** No teller stays idle while another has a long line, so service is balanced and waiting time is minimized.
    - **Consistent Wait Times:** Single queues typically show lower standard deviation in total service times, indicating a more consistent customer experience.
 
- ### Multiple Queues
    - **Effective at Low Customer Volumes:** With few customers relative to tellers, separate queues can provide faster, immediate service.
    - **Higher Maximum Wait Times:** Multiple queues often lead to greater maximum wait times due to uneven distribution of customers.

## <u>Conclusion</u> 
The simulation shows that a single-queue system usually works better than multiple queues in real-world banking situations. A single queue offers:
- **Shorter wait times**
- **Better use of tellers (less idle time)**
- **More consistent service**
