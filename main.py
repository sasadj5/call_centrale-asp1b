import os
from serialization import structures_exist, load_structures, save_structures, initialize_structures_from_files
from call_manager import CallManager
from search import SearchManager
from autocomplete import AutocompleteManager
from did_you_mean import DidYouMeanManager
from simulation import LoadSimulation


class TelefonskaCentrala:
    def __init__(self):
        self.graph = None
        self.trie_manager = None
        self.blocked_numbers = None
        self.call_manager = None
        self.search_manager = None
        self.autocomplete_manager = None
        self.did_you_mean_manager = None
        self.simulation_manager = None
    
    def initialize_structures(self):

        print("=== TELEFONSKA CENTRALA ===")
        print("Inicijalizacija struktura podataka...")
        
        if structures_exist():
            self.graph, self.trie_manager, self.blocked_numbers = load_structures()
            
            print("Serijalizovane strukture su uspešno učitane!")
        else:
            print("Serijalizovane strukture ne postoje.")
            print("Inicijalizacija iz txt fajlova...")
            self.graph, self.trie_manager, self.blocked_numbers = initialize_structures_from_files()


            save_structures(self.graph, self.trie_manager, self.blocked_numbers)
        

        self.call_manager = CallManager(self.graph, self.blocked_numbers)
        self.search_manager = SearchManager(self.trie_manager, self.graph)
        self.autocomplete_manager = AutocompleteManager(self.trie_manager, self.graph)
        self.did_you_mean_manager = DidYouMeanManager(self.trie_manager, self.graph)
        self.simulation_manager = LoadSimulation(self.graph, self.blocked_numbers)
        
        print("\nInicijalizacija završena!")
    
    def show_statistics(self):

        stats = self.graph.get_statistics()
        print(f"\nSTATISTIKE SISTEMA:")
        print(f"  Broj telefona: {stats['total_numbers']}")
        print(f"  Broj poziva: {stats['total_calls']}")
        print(f"  Broj veza: {stats['total_edges']}")
        print(f"  Blokiranih brojeva: {len(self.blocked_numbers)}")
    
    def main_menu(self):

        while True:
            print("\n" + "="*50)
            print("=== TELEFONSKA CENTRALA - GLAVNI MENI ===")
            print("="*50)
            print("1. Simulacija poziva uživo")
            print("2. Simulacija poziva iz fajla")
            print("3. Istorija poziva između dva broja")
            print("4. Istorija poziva jednog broja")
            print("5. Pretraga (ime/prezime/broj)")
            print("6. Autocomplete")
            print("7. Simulacija opterećenja centrale")
            print("8. Izlaz")
            
            choice = input("\nIzaberite opciju (1-8): ").strip()
            
            if choice == '1':
                self.call_manager.live_call()
            
            elif choice == '2':
                filename = input("Unesite ime fajla (Enter za calls.txt): ").strip()
                if not filename:
                    filename = "calls.txt"
                
                max_calls = input("Maksimalan broj poziva za obradu (Enter za 100): ").strip()
                try:
                    max_calls = int(max_calls) if max_calls else 100
                except ValueError:
                    max_calls = 100
                
                self.call_manager.simulate_from_file(filename, max_calls)
            
            elif choice == '3':
                self.call_manager.history_two_numbers()
            
            elif choice == '4':
                self.call_manager.history_one_number()
            
            elif choice == '5':
                self.search_manager.search_menu()
            
            elif choice == '6':
                self.autocomplete_manager.autocomplete_menu()
            
            elif choice == '7':
                self.simulation_manager.start_simulation()

            elif choice == '8':
                print("\nHvala na korišćenju telefonske centrale!")
                break
            
            else:
                print("Neispravan izbor! Molimo unesite broj od 1 do 9.")
    
    def run(self):

        try:
            self.initialize_structures()
            self.main_menu()
        except KeyboardInterrupt:
            print("\n\nAplikacija je prekinuta od strane korisnika.")
        except Exception as e:
            print(f"\nGreška u aplikaciji: {e}")
            print("Molimo pokrenite aplikaciju ponovo.")
        finally:

            self.save_all_calls()
    
    def save_all_calls(self):

        try:
            if self.call_manager:
                self.call_manager.save_calls()
            if self.simulation_manager:
                self.simulation_manager.save_simulated_calls()
        except Exception as e:
            print(f"Greška pri čuvanju poziva: {e}")


def main():

    app = TelefonskaCentrala()
    app.run()


if __name__ == "__main__":
    main()
