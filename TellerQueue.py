import random


class Customer_Teller_Node:
    def __init__(self, customer_node):
        self.customer_node = customer_node
        self.next = None


class Teller_Queue:
    def __init__(self, teller_id=0):
        self.head = None
        self.tail = None
        self.length = 0
        self.teller_id = teller_id
        self.currently_serving = None

    def is_empty(self):
        return (self.head is None) and (self.tail is None)

    def generate_random_service_time(self, average_service_time):
        return round(random.uniform(0, 2 * average_service_time), 2)

    def enqueue_customer(self, customer_node):
        new_customer = Customer_Teller_Node(customer_node)
        if (self.head is None) and (self.tail is None):
            self.head = new_customer
            self.tail = new_customer
        else:
            self.tail.next = new_customer
            self.tail = new_customer
        self.length = self.length + 1

    def dequeue_customer(self):
        if (self.head is None) and (self.tail is None):
            return None

        removed_customer = self.head.customer_node
        self.length = self.length - 1

        # only single element
        if self.head == self.tail:
            self.head = None
            self.tail = None
            return removed_customer
        else:
            self.head = self.head.next
            return removed_customer

    def start_serving_customer(self):
        # removes the customer from the front of the queue and sets them as currently being served, then returns that customer.
        if self.head is not None:
            self.currently_serving = self.dequeue_customer()
            return self.currently_serving

        return None

    def finish_serving_customer(self):
        # finish the service for current customer
        if self.currently_serving is not None:
            finished_customer = self.currently_serving
            self.currently_serving = None
            return finished_customer
        return None

    def is_serving_customer(self, customer):
        # used to check if a specific customer is being served or not
        return self.currently_serving == customer

    def is_teller_busy(self):
        return self.currently_serving is not None
