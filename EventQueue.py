class Event_Node:
    def __init__(self, event_time, event_type, customer=None, teller_id=None):
        self.event_time = event_time
        self.event_type = event_type
        self.customer = customer
        self.teller_id = teller_id
        self.next = None

    def __str__(self):
        return f"{self.event_type} at time {self.event_time}"


class Event_Queue:
    def __init__(self):
        self.head = None

    def is_empty(self):
        return self.head is None

    def insert_by_time(self, event_time, event_type, customer=None, teller_id=None):
        new_event = Event_Node(event_time, event_type, customer, teller_id)

        # if queue is empty or new_event is the earliest event
        if self.head is None or event_time < self.head.event_time:
            new_event.next = self.head
            self.head = new_event
            return

        # inserting in the right chronological order
        current = self.head
        while current.next and current.next.event_time <= event_time:
            current = current.next

        new_event.next = current.next
        current.next = new_event

    def dequeue_event(self):
        if self.head is None:
            return None

        event = self.head
        self.head = self.head.next
        return event
