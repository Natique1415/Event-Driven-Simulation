import sys
import random
import math
from EventQueue import Event_Queue
from TellerQueue import Teller_Queue
from CustomerNode import Customer_Node

NO_OF_CUSTOMERS, NO_OF_TELLERS = int(sys.argv[1]), int(sys.argv[2])
SIMULATION_TIME_IN_MIN, AVERAGE_SERVICE_TIME_IN_MIN = float(sys.argv[3]), float(
    sys.argv[4]
)


def generate_customers():
    customers = []
    arrival_times = sorted(
        [
            round(random.uniform(0, SIMULATION_TIME_IN_MIN), 2)
            for _ in range(NO_OF_CUSTOMERS)
        ]
    )
    for arrival_time in arrival_times:
        customers.append(Customer_Node(arrival_time))
    return customers


def find_shortest_queue(teller_queues):
    min_length = min(queue.length for queue in teller_queues)
    shortest_queues = []

    for i, queue in enumerate(teller_queues):
        if queue.length == min_length:
            shortest_queues.append(i)

    # returns the teller id
    return random.choice(shortest_queues)


def find_free_teller(teller_queues):
    # returns the id of the first free teller it finds
    for i, queue in enumerate(teller_queues):
        if not queue.is_teller_busy():
            return i
    return None


def start_service(
    customer, current_time, teller_id, teller_queues, event_queue, teller_stats
):
    customer.service_start_time = current_time
    teller_queue = teller_queues[teller_id]
    service_duration = teller_queue.generate_random_service_time(
        AVERAGE_SERVICE_TIME_IN_MIN
    )
    service_end_time = current_time + service_duration
    customer.service_end_time = service_end_time
    teller_queue.currently_serving = customer
    teller_stats[teller_id]["service_time"] += service_duration
    event_queue.insert_by_time(
        service_end_time, "CUSTOMER_SERVICE_END", customer, teller_id
    )


def schedule_idle_event(teller_id, current_time, event_queue):
    IDLE_TIME_MIN_SECONDS = 1
    IDLE_TIME_MAX_SECONDS = 150
    idle_duration = round(
        random.randint(IDLE_TIME_MIN_SECONDS, IDLE_TIME_MAX_SECONDS) / 60, 2
    )
    idle_end_time = current_time + idle_duration

    # Cap idle time so it does not exceed simulation time / also returns actual idle time which is the time left before the simulation ends
    # max ( 0, ) is used to prevent any error where a -ve number may come up due to rounding or other such things
    if idle_end_time > SIMULATION_TIME_IN_MIN:
        actual_idle_duration = max(0, SIMULATION_TIME_IN_MIN - current_time)
        return actual_idle_duration
    else:
        event_queue.insert_by_time(idle_end_time, "TELLER_IDLE", None, teller_id)
        return idle_duration


def handle_arrival_single_queue(
    event, current_time, single_queue, teller_queues, event_queue, teller_stats
):
    customer = event.customer
    free_teller = find_free_teller(teller_queues)
    if free_teller is not None:
        start_service(
            customer,
            current_time,
            free_teller,
            teller_queues,
            event_queue,
            teller_stats,
        )
    else:
        # added to single queue, so as soon as a teller becomes free the waiting customer in single queue is assigned to that teller,
        # ensuring customers are served in order they arrived
        single_queue.enqueue_customer(customer)


def handle_service_end_single_queue(
    event,
    current_time,
    single_queue,
    teller_queues,
    event_queue,
    statistics,
    teller_stats,
):
    customer = event.customer
    teller_id = event.teller_id
    teller_queue = teller_queues[teller_id]
    if not teller_queue.is_serving_customer(customer):
        return
    teller_queue.finish_serving_customer()
    wait_time = customer.waiting_time()
    service_time = customer.service_duration()
    total_time = customer.total_time_in_bank()
    statistics.append(
        {
            "arrival_time": customer.arrival_time,
            "service_start_time": customer.service_start_time,
            "service_end_time": customer.service_end_time,
            "wait_time": wait_time,
            "service_time": service_time,
            "total_time": total_time,
        }
    )
    if not single_queue.is_empty():
        next_customer = single_queue.dequeue_customer()
        start_service(
            next_customer,
            current_time,
            teller_id,
            teller_queues,
            event_queue,
            teller_stats,
        )
    else:
        idle_time = schedule_idle_event(teller_id, current_time, event_queue)
        teller_stats[teller_id]["idle_time"] += idle_time


def handle_arrival_multiple_queues(
    event, current_time, teller_queues, event_queue, teller_stats
):
    customer = event.customer
    shortest_queue_id = find_shortest_queue(teller_queues)
    shortest_queue = teller_queues[shortest_queue_id]
    shortest_queue.enqueue_customer(customer)
    if not shortest_queue.is_teller_busy():
        customer_to_serve = shortest_queue.dequeue_customer()
        start_service(
            customer_to_serve,
            current_time,
            shortest_queue_id,
            teller_queues,
            event_queue,
            teller_stats,
        )


def handle_service_end_multiple_queues(
    event, current_time, teller_queues, event_queue, statistics, teller_stats
):
    customer = event.customer
    teller_id = event.teller_id
    teller_queue = teller_queues[teller_id]
    if not teller_queue.is_serving_customer(customer):
        return
    teller_queue.finish_serving_customer()
    wait_time = customer.waiting_time()
    service_time = customer.service_duration()
    total_time = customer.total_time_in_bank()
    statistics.append(
        {
            "arrival_time": customer.arrival_time,
            "service_start_time": customer.service_start_time,
            "service_end_time": customer.service_end_time,
            "wait_time": wait_time,
            "service_time": service_time,
            "total_time": total_time,
        }
    )
    if not teller_queue.is_empty():
        next_customer = teller_queue.dequeue_customer()
        start_service(
            next_customer,
            current_time,
            teller_id,
            teller_queues,
            event_queue,
            teller_stats,
        )
    else:
        customer_found = False
        for i, queue in enumerate(teller_queues):
            if i != teller_id and not queue.is_empty():
                stolen_customer = queue.dequeue_customer()
                start_service(
                    stolen_customer,
                    current_time,
                    teller_id,
                    teller_queues,
                    event_queue,
                    teller_stats,
                )
                customer_found = True
                break
        if not customer_found:
            idle_time = schedule_idle_event(teller_id, current_time, event_queue)
            teller_stats[teller_id]["idle_time"] += idle_time


def handle_teller_idle(
    event,
    current_time,
    regime_type,
    single_queue,
    teller_queues,
    event_queue,
    teller_stats,
):
    teller_id = event.teller_id
    teller_queue = teller_queues[teller_id]
    if teller_queue.is_teller_busy():
        return
    if regime_type == "single":
        if not single_queue.is_empty():
            next_customer = single_queue.dequeue_customer()
            start_service(
                next_customer,
                current_time,
                teller_id,
                teller_queues,
                event_queue,
                teller_stats,
            )
        else:
            idle_time = schedule_idle_event(teller_id, current_time, event_queue)
            teller_stats[teller_id]["idle_time"] += idle_time
    else:
        customer_found = False
        for i, queue in enumerate(teller_queues):
            if i != teller_id and not queue.is_empty() and not queue.is_teller_busy():
                stolen_customer = queue.dequeue_customer()
                start_service(
                    stolen_customer,
                    current_time,
                    teller_id,
                    teller_queues,
                    event_queue,
                    teller_stats,
                )
                customer_found = True
                break
        if not customer_found:
            idle_time = schedule_idle_event(teller_id, current_time, event_queue)
            teller_stats[teller_id]["idle_time"] += idle_time


def run_single_simulation(regime_type, customers):
    current_time = 0.0
    event_queue = Event_Queue()
    teller_queues = [Teller_Queue(i) for i in range(NO_OF_TELLERS)]

    # single, shared queue when running the "single-queue" regime (where all customers line up together).
    # -1 is used as a teller_id to represent that importance of this
    single_queue = Teller_Queue(-1) if regime_type == "single" else None

    statistics = []
    teller_stats = [
        {"service_time": 0.0, "idle_time": 0.0} for _ in range(NO_OF_TELLERS)
    ]
    for customer in customers:
        event_queue.insert_by_time(customer.arrival_time, "CUSTOMER_ARRIVAL", customer)
    while not event_queue.is_empty():
        current_event = event_queue.dequeue_event()
        current_time = current_event.event_time
        if current_time > SIMULATION_TIME_IN_MIN:
            break
        if current_event.event_type == "CUSTOMER_ARRIVAL":
            if regime_type == "single":
                handle_arrival_single_queue(
                    current_event,
                    current_time,
                    single_queue,
                    teller_queues,
                    event_queue,
                    teller_stats,
                )
            else:
                handle_arrival_multiple_queues(
                    current_event,
                    current_time,
                    teller_queues,
                    event_queue,
                    teller_stats,
                )
        elif current_event.event_type == "CUSTOMER_SERVICE_END":
            if regime_type == "single":
                handle_service_end_single_queue(
                    current_event,
                    current_time,
                    single_queue,
                    teller_queues,
                    event_queue,
                    statistics,
                    teller_stats,
                )
            else:
                handle_service_end_multiple_queues(
                    current_event,
                    current_time,
                    teller_queues,
                    event_queue,
                    statistics,
                    teller_stats,
                )
        elif current_event.event_type == "TELLER_IDLE":
            handle_teller_idle(
                current_event,
                current_time,
                regime_type,
                single_queue,
                teller_queues,
                event_queue,
                teller_stats,
            )
    for i, teller_stat in enumerate(teller_stats):
        if teller_stat["service_time"] == 0:
            teller_stat["idle_time"] = SIMULATION_TIME_IN_MIN
        else:
            max_idle = SIMULATION_TIME_IN_MIN - teller_stat["service_time"]
            # Prevent negative idle time if, due to rounding, service_time > SIMULATION_TIME_IN_MIN
            teller_stat["idle_time"] = max(0, min(teller_stat["idle_time"], max_idle))
    return statistics, teller_stats


def print_statistics(regime_name, statistics, teller_stats):
    print(f"\n{regime_name} RESULTS")
    if statistics:
        avg_wait = sum(stats["wait_time"] for stats in statistics) / len(statistics)
        avg_service = sum(stats["service_time"] for stats in statistics) / len(
            statistics
        )
        avg_total = sum(stats["total_time"] for stats in statistics) / len(statistics)
        max_wait = max(stats["wait_time"] for stats in statistics)
        service_end_times = [stats["service_end_time"] for stats in statistics]
        arrival_times = [stats["arrival_time"] for stats in statistics]
        total_service_span = max(service_end_times) - min(arrival_times)
        total_times = [stats["total_time"] for stats in statistics]
        mean_total_time = avg_total
        variance = sum((x - mean_total_time) ** 2 for x in total_times) / len(
            total_times
        )
        stdev_total_time = math.sqrt(variance)
        total_service_time = sum(ts["service_time"] for ts in teller_stats)
        total_idle_time = sum(ts["idle_time"] for ts in teller_stats)
        print(f"Total customers served: {len(statistics)}/{NO_OF_CUSTOMERS}")
        print(
            f"Total time required to serve all customers: {total_service_span:.2f} minutes"
        )
        print(
            f"Number of tellers and type of queuing: {NO_OF_TELLERS} tellers, {'Common Queue' if 'SINGLE' in regime_name else 'Multiple Queues'}"
        )
        print(f"Average wait time: {avg_wait:.2f} minutes")
        print(f"Average service time: {avg_service:.2f} minutes")
        print(f"Average total time in bank: {avg_total:.2f} minutes")
        print(f"Standard deviation of total time: {stdev_total_time:.2f} minutes")
        print(f"Maximum wait time: {max_wait:.2f} minutes")
        print(f"Total teller service time: {total_service_time:.2f} minutes")
        print(f"Total teller idle time: {total_idle_time:.2f} minutes")
    else:
        print("No customers served in the simulation time")


def main():
    print("BANK SIMULATION")
    print(f"Parameters: {NO_OF_CUSTOMERS} customers, {NO_OF_TELLERS} tellers")
    print(
        f"Simulation time: {SIMULATION_TIME_IN_MIN} min, Avg service: {AVERAGE_SERVICE_TIME_IN_MIN} min"
    )

    all_customers = generate_customers()
    print("\nCustomer arrival times:")
    for customer in all_customers[:5]:
        print(f"  {customer}")
    if len(all_customers) > 5:
        print(f"  ... and {len(all_customers)-5} more customers")

    # Different list for single and multiple to provide them with independent set of customers that cannot interfere with each other's data
    single_customers = [Customer_Node(c.arrival_time) for c in all_customers]
    multiple_customers = [Customer_Node(c.arrival_time) for c in all_customers]

    single_stats, single_teller_stats = run_single_simulation(
        "single", single_customers
    )
    multiple_stats, multiple_teller_stats = run_single_simulation(
        "multiple", multiple_customers
    )
    print_statistics("SINGLE QUEUE", single_stats, single_teller_stats)
    print_statistics("MULTIPLE QUEUES", multiple_stats, multiple_teller_stats)


if __name__ == "__main__":
    main()
