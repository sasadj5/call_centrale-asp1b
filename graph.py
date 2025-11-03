from collections import defaultdict
from utils import parse_duration
import datetime

class PhoneNode:
    def __init__(self, phone_number, full_name=""):
        self.phone_number = phone_number
        self.full_name = full_name
        self.incoming_calls = 0
        self.outgoing_calls = 0
        self.total_incoming_duration = 0
        self.total_outgoing_duration = 0
        self.callers = set()
        self.callees = set()
        self.popularity_score = 0.0
    
    def add_incoming_call(self, caller_phone, duration_seconds):

        self.incoming_calls += 1
        self.total_incoming_duration += duration_seconds
        self.callers.add(caller_phone)
    
    def add_outgoing_call(self, callee_phone, duration_seconds):

        self.outgoing_calls += 1
        self.total_outgoing_duration += duration_seconds
        self.callees.add(callee_phone)


class CallEdge:
    def __init__(self, caller_phone, callee_phone):
        self.caller_phone = caller_phone
        self.callee_phone = callee_phone
        self.call_count = 0
        self.total_duration = 0
        self.calls = []
    
    def add_call(self, datetime_str, duration_str):

        self.call_count += 1
        duration_seconds = parse_duration(duration_str)
        self.total_duration += duration_seconds
        
        self.calls.append({
            'datetime': datetime_str,
            'duration': duration_str,
            'duration_seconds': duration_seconds
        })
    
    def get_average_duration(self):

        if self.call_count == 0:
            return 0
        return self.total_duration / self.call_count


class PopularityGraph:
    def __init__(self):
        self.nodes = {}
        self.edges = {}
        self.all_calls = []
    
    def add_phone(self, phone_number, full_name=""):

        if phone_number not in self.nodes:
            self.nodes[phone_number] = PhoneNode(phone_number, full_name)
    
    def add_call(self, caller_phone, callee_phone, datetime_str, duration_str):

        self.add_phone(caller_phone)
        self.add_phone(callee_phone)

        edge_key = (caller_phone, callee_phone)
        

        if edge_key not in self.edges:
            self.edges[edge_key] = CallEdge(caller_phone, callee_phone)
        
        self.edges[edge_key].add_call(datetime_str, duration_str)
        

        duration_seconds = parse_duration(duration_str)
        self.nodes[caller_phone].add_outgoing_call(callee_phone, duration_seconds)
        self.nodes[callee_phone].add_incoming_call(caller_phone, duration_seconds)
        

        self.all_calls.append({
            'caller': caller_phone,
            'callee': callee_phone,
            'datetime': datetime_str,
            'duration': duration_str,
            'duration_seconds': duration_seconds
        })
    
    def calculate_popularity(self, phone_number):

        if phone_number not in self.nodes:
            return 0.0
        
        node = self.nodes[phone_number]
        

        call_count_factor = 0.4
        duration_factor = 0.3
        caller_popularity_factor = 0.3
        

        incoming_score = node.incoming_calls * call_count_factor
        

        duration_minutes = node.total_incoming_duration / 60
        duration_score = duration_minutes * duration_factor
        

        caller_popularity_sum = 0
        caller_count = 0
        for caller_phone in node.callers:
            if caller_phone in self.nodes:
                caller_popularity_sum += self.nodes[caller_phone].popularity_score
                caller_count += 1
        
        avg_caller_popularity = caller_popularity_sum / caller_count if caller_count > 0 else 0
        caller_popularity_score = avg_caller_popularity * caller_popularity_factor
        
        total_popularity = incoming_score + duration_score + caller_popularity_score
        node.popularity_score = total_popularity
        
        return total_popularity
    
    def update_all_popularities(self):

        for _ in range(3):
            for phone_number in self.nodes:
                self.calculate_popularity(phone_number)
    
    def get_top_popular(self, n=5):

        self.update_all_popularities()
        
        sorted_nodes = sorted(
            self.nodes.values(),
            key=lambda node: node.popularity_score,
            reverse=True
        )
        
        return sorted_nodes[:n]
    
    def get_calls_between(self, phone1, phone2):
        calls = []

        for edge_key, edge in self.edges.items():
            if edge_key[1] == phone1 and edge_key[0] == phone2:
                for call in edge.calls:
                    calls.append({
                        **call,
                        'type': 'primljen',
                        'other_number': edge_key[0]
                    })

        for edge_key, edge in self.edges.items():
            if edge_key[0] == phone1 and edge_key[1] == phone2:
                for call in edge.calls:
                    calls.append({
                        **call,
                        'type': 'upućen',
                        'other_number': edge_key[1]
                    })

        from utils import parse_datetime
        from datetime import datetime
        calls.sort(key=lambda call: parse_datetime(call['datetime']) or datetime.min)

        return calls
    
    def get_calls_for_number(self, phone_number):

        calls = []
        

        for edge_key, edge in self.edges.items():
            if edge_key[1] == phone_number:
                for call in edge.calls:
                    calls.append({
                        **call,
                        'type': 'primljen',
                        'other_number': edge_key[0]
                    })
        

        for edge_key, edge in self.edges.items():
            if edge_key[0] == phone_number:
                for call in edge.calls:
                    calls.append({
                        **call,
                        'type': 'upućen',
                        'other_number': edge_key[1]
                    })
        

        from utils import parse_datetime
        from datetime import datetime
        calls.sort(key=lambda call: parse_datetime(call['datetime']) or datetime.min)
        
        return calls
    
    def get_average_call_duration(self):

        if not self.all_calls:
            return 0
        
        total_duration = sum(call['duration_seconds'] for call in self.all_calls)
        return total_duration / len(self.all_calls)
    
    def get_statistics(self):

        return {
            'total_numbers': len(self.nodes),
            'total_calls': len(self.all_calls),
            'total_edges': len(self.edges),
            'average_duration': self.get_average_call_duration()
        }
