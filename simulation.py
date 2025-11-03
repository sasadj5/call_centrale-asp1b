import random
import time
import threading
from datetime import datetime
from utils import load_phones_from_file, normalize_phone, format_duration
from nonblocking_process import KeyboardThread


class LoadSimulation:
    def __init__(self, graph, blocked_numbers):
        self.graph = graph
        self.blocked_numbers = blocked_numbers
        self.phones_data = load_phones_from_file('phones.txt')
        self.phone_numbers = list(self.phones_data.keys())
        
        self.is_running = False
        self.is_paused = False
        self.stop_simulation = False
        
        self.total_calls_generated = 0
        self.total_calls_blocked = 0
        self.total_duration = 0
        self.start_time = None
        self.end_time = None
        self.simulated_calls = []
        

        self.call_stats = {
            'total_calls': 0,
            'blocked_calls': 0,
            'successful_calls': 0,
            'total_duration_seconds': 0,
            'call_durations': []
        }
    
    def generate_random_call(self):

        caller = random.choice(self.phone_numbers)
        callee = random.choice(self.phone_numbers)
        

        while caller == callee:
            callee = random.choice(self.phone_numbers)
        

        now = datetime.now()
        random_days_ago = random.randint(0, 30)
        random_hours = random.randint(0, 23)
        random_minutes = random.randint(0, 59)
        random_seconds = random.randint(0, 59)
        
        call_datetime = now.replace(
            day=max(1, now.day - random_days_ago),
            hour=random_hours,
            minute=random_minutes,
            second=random_seconds
        )
        

        duration_hours = random.randint(0, 0)
        duration_minutes = random.randint(0, 30)
        duration_seconds = random.randint(0, 59)
        
        duration_str = f"{duration_hours:02d}:{duration_minutes:02d}:{duration_seconds:02d}"
        datetime_str = call_datetime.strftime('%d.%m.%Y %H:%M:%S')
        
        return {
            'caller': caller,
            'callee': callee,
            'datetime': datetime_str,
            'duration': duration_str,
            'duration_seconds': duration_hours * 3600 + duration_minutes * 60 + duration_seconds
        }
    
    def process_call(self, call):

        caller = call['caller']
        callee = call['callee']
        

        if caller in self.blocked_numbers or callee in self.blocked_numbers:
            self.call_stats['blocked_calls'] += 1
            return False
        

        self.graph.add_call(
            caller,
            callee,
            call['datetime'],
            call['duration']
        )
        

        self.simulated_calls.append(call)
        

        self.call_stats['successful_calls'] += 1
        self.call_stats['total_duration_seconds'] += call['duration_seconds']
        self.call_stats['call_durations'].append(call['duration_seconds'])
        
        return True
    
    def simulation_worker(self):

        calls_per_second = 1000 / 60
        call_interval = 1.0 / calls_per_second
        total_calls_target = 1000
        last_progress_update = 0
        
        while self.is_running and not self.stop_simulation:
            if not self.is_paused:

                call = self.generate_random_call()
                self.call_stats['total_calls'] += 1
                

                success = self.process_call(call)
                

                current_calls = self.call_stats['total_calls']
                if current_calls - last_progress_update >= 50 or current_calls >= total_calls_target:
                    progress = (current_calls / total_calls_target) * 100
                    print(f"\rProgres: {current_calls}/1000 ({progress:.1f}%)", end="", flush=True)
                    last_progress_update = current_calls
                

                time.sleep(call_interval)
            else:
                time.sleep(0.1)
    
    def start_simulation(self):

        print("\n=== SIMULACIJA OPTEREĆENJA TELEFONSKE CENTRALE ===")
        print("Simulacija će trajati 1 minut i generisati 1000 poziva.")
        print("Komande:")
        print("  'p' - pauziraj simulaciju")
        print("  'c' - nastavi simulaciju")
        print("  'q' - zaustavi simulaciju")
        print("\nUnesite komandu i pritisnite Enter:")
        

        self.call_stats = {
            'total_calls': 0,
            'blocked_calls': 0,
            'successful_calls': 0,
            'total_duration_seconds': 0,
            'call_durations': []
        }
        
        self.is_running = True
        self.is_paused = False
        self.stop_simulation = False
        self.start_time = time.time()
        

        simulation_thread = threading.Thread(target=self.simulation_worker)
        simulation_thread.start()
        

        while self.is_running and not self.stop_simulation:
            try:
                command = input().strip().lower()
                if command == 'p':
                    self.is_paused = True
                    print("[PAUZA] Simulacija je pauzirana.")
                elif command == 'c':
                    self.is_paused = False
                    print("[NASTAVAK] Simulacija je nastavljena.")
                elif command == 'q':
                    self.stop_simulation = True
                    print("[ZAUSTAVLJANJE] Simulacija se zaustavlja...")
                    break
                else:
                    print("Neispravna komanda! Koristite: p (pauza), c (nastavak), q (izlaz)")
            except KeyboardInterrupt:
                self.stop_simulation = True
                break
        

        simulation_thread.join(timeout=5)
        
        self.is_running = False
        self.end_time = time.time()
        

        print("\nSimulacija završena!")
        

        self.show_report()
    
    def show_report(self):

        print("\n" + "="*60)
        print("IZVEŠTAJ SIMULACIJE OPTEREĆENJA")
        print("="*60)
        

        total_time = self.end_time - self.start_time if self.end_time and self.start_time else 0
        print(f"Ukupno vreme simulacije: {format_duration(int(total_time))}")
        print(f"Ukupno generisanih poziva: {self.call_stats['total_calls']}")
        print(f"Blokiranih poziva: {self.call_stats['blocked_calls']}")
        print(f"Uspešnih poziva: {self.call_stats['successful_calls']}")
        

        if self.call_stats['call_durations']:
            avg_duration = sum(self.call_stats['call_durations']) / len(self.call_stats['call_durations'])
            print(f"Prosečno trajanje poziva: {format_duration(int(avg_duration))}")
        

        print("\nTOP 5 NAJPOPULARNIJIH BROJEVA:")
        print("-" * 40)
        
        top_popular = self.graph.get_top_popular(5)
        for i, node in enumerate(top_popular, 1):
            print(f"{i}. Broj: {node.phone_number}")
            print(f"   Ime: {node.full_name}")
            print(f"   Popularnost: {node.popularity_score:.2f}")
            print(f"   Primljenih poziva: {node.incoming_calls}")
            print(f"   Ukupno trajanje: {format_duration(node.total_incoming_duration)}")
            print()
        

        stats = self.graph.get_statistics()
        print("STATISTIKE GRAFA:")
        print(f"  Ukupno brojeva: {stats['total_numbers']}")
        print(f"  Ukupno poziva: {stats['total_calls']}")
        print(f"  Ukupno veza: {stats['total_edges']}")
        print(f"  Prosečno trajanje: {format_duration(int(stats['average_duration']))}")
        
        print("\nSimulacija je završena!")

    
    def save_simulated_calls(self):

        if self.simulated_calls:
            from serialization import save_calls
            if save_calls(self.simulated_calls, 'simulated_calls.pkl'):
                pass
            else:
                print("Greška pri čuvanju simuliranih poziva!")
