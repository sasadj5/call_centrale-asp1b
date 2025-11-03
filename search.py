from utils import normalize_phone, validate_phone


class SearchManager:
    def __init__(self, trie_manager, graph):
        self.trie_manager = trie_manager
        self.graph = graph
    
    def search_by_name(self, name_prefix):

        print(f"\n=== PRETRAGA PO IMENU: '{name_prefix}' ===")
        

        results = self.trie_manager.search_by_name(name_prefix)
        
        if not results:
            print(f"Nema rezultata za ime '{name_prefix}'")
            return
        

        search_results = []
        for name, data_list in results:
            for data in data_list:
                phone = data['phone']
                full_name = data['full_name']
                

                popularity = self.graph.calculate_popularity(phone)
                
                search_results.append({
                    'name': name,
                    'full_name': full_name,
                    'phone': phone,
                    'popularity': popularity
                })
        

        search_results.sort(key=lambda x: x['popularity'], reverse=True)
        

        print(f"Pronađeno {len(search_results)} rezultata:")
        print("-" * 60)
        
        for i, result in enumerate(search_results, 1):
            print(f"{i}. Ime: {result['name']}")
            print(f"   Puno ime: {result['full_name']}")
            print(f"   Broj: {result['phone']}")
            print(f"   Popularnost: {result['popularity']:.2f}")
            print()
    
    def search_by_surname(self, surname_prefix):

        print(f"\n=== PRETRAGA PO PREZIMENU: '{surname_prefix}' ===")
        

        results = self.trie_manager.search_by_surname(surname_prefix)
        
        if not results:
            print(f"Nema rezultata za prezime '{surname_prefix}'")
            return
        

        search_results = []
        for surname, data_list in results:
            for data in data_list:
                phone = data['phone']
                full_name = data['full_name']
                

                popularity = self.graph.calculate_popularity(phone)
                
                search_results.append({
                    'surname': surname,
                    'full_name': full_name,
                    'phone': phone,
                    'popularity': popularity
                })
        

        search_results.sort(key=lambda x: x['popularity'], reverse=True)
        

        print(f"Pronađeno {len(search_results)} rezultata:")
        print("-" * 60)
        
        for i, result in enumerate(search_results, 1):
            print(f"{i}. Prezime: {result['surname']}")
            print(f"   Puno ime: {result['full_name']}")
            print(f"   Broj: {result['phone']}")
            print(f"   Popularnost: {result['popularity']:.2f}")
            print()
    
    def search_by_phone(self, phone_prefix):

        print(f"\n=== PRETRAGA PO BROJU: '{phone_prefix}' ===")
        

        normalized_prefix = normalize_phone(phone_prefix)
        
        if not validate_phone(normalized_prefix):
            print("Neispravan format broja!")
            return
        

        results = self.trie_manager.search_by_phone(normalized_prefix)
        
        if not results:
            print(f"Nema rezultata za broj '{phone_prefix}'")
            return
        

        search_results = []
        for phone, data_list in results:
            for data in data_list:
                full_name = data['full_name']
                

                popularity = self.graph.calculate_popularity(phone)
                
                search_results.append({
                    'phone': phone,
                    'full_name': full_name,
                    'popularity': popularity
                })
        

        search_results.sort(key=lambda x: x['popularity'], reverse=True)
        

        print(f"Pronađeno {len(search_results)} rezultata:")
        print("-" * 60)
        
        for i, result in enumerate(search_results, 1):
            print(f"{i}. Broj: {result['phone']}")
            print(f"   Puno ime: {result['full_name']}")
            print(f"   Popularnost: {result['popularity']:.2f}")
            print()
    
    def search_menu(self):

        while True:
            print("\n=== MENI PRETRAGE ===")
            print("1. Pretraga po imenu")
            print("2. Pretraga po prezimenu")
            print("3. Pretraga po broju telefona")
            print("4. Povratak na glavni meni")
            
            choice = input("\nIzaberite opciju (1-4): ").strip()
            
            if choice == '1':
                name = input("Unesite ime za pretragu: ").strip()
                if name:
                    self.search_by_name(name)
            
            elif choice == '2':
                surname = input("Unesite prezime za pretragu: ").strip()
                if surname:
                    self.search_by_surname(surname)
            
            elif choice == '3':
                phone = input("Unesite broj telefona za pretragu: ").strip()
                if phone:
                    self.search_by_phone(phone)
            
            elif choice == '4':
                break
            
            else:
                print("Neispravan izbor!")
