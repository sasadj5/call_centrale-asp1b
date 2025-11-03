import pickle
import os


def save_calls(calls, filename):

    try:
        with open(filename, 'wb') as f:
            pickle.dump(calls, f)
        return True
    except Exception as e:
        print(f"Greška pri čuvanju poziva u {filename}: {e}")
        return False


def load_calls(filename):

    try:
        if os.path.exists(filename):
            with open(filename, 'rb') as f:
                return pickle.load(f)
        return []
    except Exception as e:
        print(f"Greška pri učitavanju poziva iz {filename}: {e}")
        return []


def save_structures(graph, trie_manager, blocked_numbers):

    try:

        with open('graph.pkl', 'wb') as f:
            pickle.dump(graph, f)
        

        with open('trie_names.pkl', 'wb') as f:
            pickle.dump(trie_manager.names_trie, f)
        
        with open('trie_surnames.pkl', 'wb') as f:
            pickle.dump(trie_manager.surnames_trie, f)
        
        with open('trie_phones.pkl', 'wb') as f:
            pickle.dump(trie_manager.phones_trie, f)
        

        with open('blocked.pkl', 'wb') as f:
            pickle.dump(blocked_numbers, f)
        
        print("Strukture podataka su uspešno sačuvane!")
        return True
        
    except Exception as e:
        print(f"Greška pri čuvanju struktura: {e}")
        return False


def load_structures():

    try:

        required_files = ['graph.pkl', 'trie_names.pkl', 'trie_surnames.pkl', 'trie_phones.pkl', 'blocked.pkl']
        
        for file in required_files:
            if not os.path.exists(file):
                print(f"Fajl {file} ne postoji!")
                return None, None, None
        

        with open('graph.pkl', 'rb') as f:
            graph = pickle.load(f)
        

        with open('trie_names.pkl', 'rb') as f:
            names_trie = pickle.load(f)
        
        with open('trie_surnames.pkl', 'rb') as f:
            surnames_trie = pickle.load(f)
        
        with open('trie_phones.pkl', 'rb') as f:
            phones_trie = pickle.load(f)
        

        from trie import PhoneTrieManager
        trie_manager = PhoneTrieManager()
        trie_manager.names_trie = names_trie
        trie_manager.surnames_trie = surnames_trie
        trie_manager.phones_trie = phones_trie
        

        with open('blocked.pkl', 'rb') as f:
            blocked_numbers = pickle.load(f)
        

        live_calls = load_calls('live_calls.pkl')
        simulated_calls = load_calls('simulated_calls.pkl')
        
        additional_calls = live_calls + simulated_calls
        if additional_calls:
            batch_size = 10000
            for i in range(0, len(additional_calls), batch_size):
                batch = additional_calls[i:i+batch_size]
                for call in batch:
                    graph.add_call(
                        call['caller'],
                        call['callee'],
                        call['datetime'],
                        call['duration']
                    )

        return graph, trie_manager, blocked_numbers
        
    except Exception as e:
        print(f"Greška pri učitavanju struktura: {e}")
        return None, None, None


def structures_exist():

    required_files = ['graph.pkl', 'trie_names.pkl', 'trie_surnames.pkl', 'trie_phones.pkl', 'blocked.pkl']
    return all(os.path.exists(file) for file in required_files)

def initialize_structures_from_files():

    from utils import load_phones_from_file, load_calls_from_file, load_blocked_numbers
    from graph import PopularityGraph
    from trie import PhoneTrieManager

    phones_data = load_phones_from_file('phones.txt')
    calls_data = load_calls_from_file('calls.txt')
    blocked_numbers = load_blocked_numbers('blocked.txt')

    """live_calls = load_calls('live_calls.pkl')
    simulated_calls = load_calls('simulated_calls.pkl')"""

    all_calls = calls_data #+ live_calls + simulated_calls
    

    graph = PopularityGraph()
    

    trie_manager = PhoneTrieManager()
    

    print("Dodavanje brojeva u strukture...")
    for phone, full_name in phones_data.items():
        graph.add_phone(phone, full_name)
        trie_manager.add_contact(phone, full_name)
    

    print("Dodavanje poziva u graf...")
    batch_size = 10000
    for i in range(0, len(all_calls), batch_size):
        batch = all_calls[i:i+batch_size]
        for call in batch:
            graph.add_call(
                call['caller'],
                call['callee'],
                call['datetime'],
                call['duration']
            )
        if i % (batch_size * 10) == 0:
            print(f"Obrađeno {i}/{len(all_calls)} poziva...")
    
    print("Ažuriranje popularnosti...")
    graph.update_all_popularities()
    
    print(f"Inicijalizacija završena!")
    
    return graph, trie_manager, blocked_numbers
