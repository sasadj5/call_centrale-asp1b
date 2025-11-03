import time
import threading
from datetime import datetime

import utils
from utils import parse_datetime, format_duration, validate_phone, normalize_phone
from nonblocking_process import KeyboardThread


class CallManager:
    def __init__(self, graph, blocked_numbers):
        self.graph = graph
        self.blocked_numbers = blocked_numbers
        self.stop_call = False
        self.live_calls = []
    
    def is_blocked(self, phone_number):

        normalized = normalize_phone(phone_number)
        return normalized in self.blocked_numbers
    
    def live_call(self):

        print("\n=== SIMULACIJA POZIVA UŽIVO ===")
        

        while True:
            caller = input("Unesite broj pozivaoca: ").strip()
            caller_normalized = normalize_phone(caller)
            
            if not validate_phone(caller_normalized):
                print("Neispravan broj pozivaoca!")
                continue
            

            if caller_normalized not in self.graph.nodes:
                print(f"Broj {caller} ne postoji u imeniku!")

                from did_you_mean import DidYouMeanManager
                did_you_mean = DidYouMeanManager(None, self.graph)
                did_you_mean.show_phone_suggestions(caller)
                continue
            
            if self.is_blocked(caller_normalized):
                print(f"Poziv blokiran - broj {caller} je blokiran!")
                return
            
            break
        

        while True:
            callee = input("Unesite broj pozvanog: ").strip()
            callee_normalized = normalize_phone(callee)
            
            if not validate_phone(callee_normalized):
                print("Neispravan broj pozvanog!")
                continue
            

            if callee_normalized not in self.graph.nodes:
                print(f"Broj {callee} ne postoji u imeniku!")

                from did_you_mean import DidYouMeanManager
                did_you_mean = DidYouMeanManager(None, self.graph)
                did_you_mean.show_phone_suggestions(callee)
                continue
            
            if self.is_blocked(callee_normalized):
                print(f"Poziv blokiran - broj {callee} je blokiran!")
                return
            
            if caller_normalized == callee_normalized:
                print("Ne možete pozvati sami sebe!")
                continue
            
            break
        

        print(f"\nPoziv između {caller} i {callee} je u toku...")
        print("Pritisnite Enter za prekid poziva")
        
        start_time = time.time()
        self.stop_call = False
        

        def input_callback(inp):
            self.stop_call = True
        
        kthread = KeyboardThread(input_callback)
        

        while not self.stop_call:
            elapsed = time.time() - start_time
            print(f"\rProšlo vremena: {format_duration(int(elapsed))}", end="", flush=True)
            time.sleep(1)
        
        end_time = time.time()
        duration_seconds = int(end_time - start_time)
        
        print(f"\n\nPoziv je završen!")
        print(f"Pozivaoc: {caller}")
        print(f"Pozvani: {callee}")
        print(f"Datum i vreme početka: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
        print(f"Trajanje poziva: {format_duration(duration_seconds)}")
        

        call_data = {
            'caller': caller_normalized,
            'callee': callee_normalized,
            'datetime': datetime.now().strftime('%d.%m.%Y %H:%M:%S'),
            'duration': format_duration(duration_seconds),
            'duration_seconds': duration_seconds
        }
        
        self.graph.add_call(
            caller_normalized,
            callee_normalized,
            call_data['datetime'],
            call_data['duration']
        )
        

        self.live_calls.append(call_data)
        
        print("Poziv je dodat.")
    
    def simulate_from_file(self, filename="calls.txt", max_calls=100):

        print(f"\n=== SIMULACIJA POZIVA IZ FAJLA: {filename} ===")
        
        from utils import load_calls_from_file
        
        calls = load_calls_from_file(filename)
        
        if not calls:
            print("Nema poziva u fajlu!")
            return
        

        calls_to_process = calls[:max_calls]
        
        print(f"Obrađuje se {len(calls_to_process)} poziva...")
        
        for i, call in enumerate(calls_to_process):
            caller = call['caller']
            callee = call['callee']
            

            if self.is_blocked(caller) or self.is_blocked(callee):
                print(f"Poziv blokiran - broj je blokiran: {caller} -> {callee}")
                continue


            """call_data = {
                'caller': caller,
                'callee': callee,
                'datetime': call['datetime'],
                'duration': call['duration'],
                'duration_seconds': utils.parse_duration(call['duration'])
            }
            
            self.graph.add_call(
                caller,
                callee,
                call['datetime'],
                call['duration']
            )
            
            # Dodaj u listu poziva
            self.live_calls.append(call_data)"""


            print(f"\nPoziv {i+1}:")
            print(f"  Pozivaoc: {caller}")
            print(f"  Pozvani: {callee}")
            print(f"  Datum i vreme: {call['datetime']}")
            print(f"  Trajanje: {call['duration']}")
        
        print(f"\nSimulacija završena!")
    
    def history_two_numbers(self):

        print("\n=== ISTORIJA POZIVA IZMEĐU DVA BROJA ===")
        

        while True:
            phone1 = input("Unesite prvi broj: ").strip()
            phone1_normalized = normalize_phone(phone1)
            
            if not validate_phone(phone1_normalized):
                print("Neispravan broj!")
                continue
            
            break
        

        while True:
            phone2 = input("Unesite drugi broj: ").strip()
            phone2_normalized = normalize_phone(phone2)
            
            if not validate_phone(phone2_normalized):
                print("Neispravan broj!")
                continue
            
            if phone1_normalized == phone2_normalized:
                print("Brojevi moraju biti različiti!")
                continue
            
            break

        calls = self.graph.get_calls_between(phone1_normalized, phone2_normalized)

        
        if not calls:
            print(f"Nema poziva između brojeva {phone1} i {phone2}")
            return
        
        print(f"\nIstorija poziva između {phone1} i {phone2}:")
        print("-" * 60)

        for i, call in enumerate(calls, 1):
            if call['type'] == 'primljen':
                direction = f"{phone2} -> {phone1}"
            else:
                direction = f"{phone1} -> {phone2}"

            print(f"{i}. Datum: {call['datetime']}")
            print(f"   Trajanje: {call['duration']}")
            print(f"   Smer: {direction}")
            print()
    
    def history_one_number(self):

        print("\n=== ISTORIJA POZIVA JEDNOG BROJA ===")
        

        while True:
            phone = input("Unesite broj telefona: ").strip()
            phone_normalized = normalize_phone(phone)
            
            if not validate_phone(phone_normalized):
                print("Neispravan broj!")
                continue
            
            break
        

        calls = self.graph.get_calls_for_number(phone_normalized)
        
        if not calls:
            print(f"Nema poziva za broj {phone}")
            return
        
        print(f"\nIstorija poziva za broj {phone}:")
        print("-" * 50)
        
        for i, call in enumerate(calls, 1):
            call_type = "Primljen" if call['type'] == 'primljen' else "Upućen"
            
            print(f"{i}. Datum: {call['datetime']}")
            print(f"   Trajanje: {call['duration']}")
            print(f"   Tip: {call_type}")
            print(f"   Drugi broj: {call['other_number']}")
            print()
    
    def save_calls(self):

        if self.live_calls:
            from serialization import save_calls
            if save_calls(self.live_calls, 'live_calls.pkl'):
                print(f"Sačuvano {len(self.live_calls)} poziva")
            else:
                print("Greška pri čuvanju poziva!")
