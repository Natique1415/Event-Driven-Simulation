class Customer_Node:
    def __init__(self, arrival_time, service_start_time=None, service_end_time=None):
        self.arrival_time = arrival_time
        self.service_start_time = service_start_time
        self.service_end_time = service_end_time

    def __str__(self):
        return f"Customer arrived at {self.arrival_time}"

    def waiting_time(self):
        if self.service_start_time is not None:
            return self.service_start_time - self.arrival_time

        # Customer hasn't been served yet
        return None

    def service_duration(self):
        if (self.service_start_time is not None) and (
            self.service_end_time is not None
        ):
            return self.service_end_time - self.service_start_time
        return None

    def total_time_in_bank(self):
        if self.service_end_time is not None:
            return self.service_end_time - self.arrival_time
        return None
