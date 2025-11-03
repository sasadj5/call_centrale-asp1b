from utils import normalize_phone, validate_phone


class AutocompleteManager:
    def __init__(self, trie_manager, graph):
        self.trie_manager = trie_manager
        self.graph = graph
    
    def autocomplete_names(self, prefix, max_suggestions=10):

        if not prefix:
            return []
        

        results = self.trie_manager.search_by_name(prefix)
        

        suggestions = []
        for name, data_list in results:
            for data in data_list:
                phone = data['phone']
                full_name = data['full_name']
                

                popularity = self.graph.calculate_popularity(phone)
                
                suggestions.append({
                    'name': name,
                    'full_name': full_name,
                    'phone': phone,
                    'popularity': popularity
                })
        

        suggestions.sort(key=lambda x: x['popularity'], reverse=True)
        
        return suggestions[:max_suggestions]
    
    def autocomplete_surnames(self, prefix, max_suggestions=10):

        if not prefix:
            return []
        

        results = self.trie_manager.search_by_surname(prefix)
        

        suggestions = []
        for surname, data_list in results:
            for data in data_list:
                phone = data['phone']
                full_name = data['full_name']
                

                popularity = self.graph.calculate_popularity(phone)
                
                suggestions.append({
                    'surname': surname,
                    'full_name': full_name,
                    'phone': phone,
                    'popularity': popularity
                })
        

        suggestions.sort(key=lambda x: x['popularity'], reverse=True)
        
        return suggestions[:max_suggestions]
    
    def autocomplete_phones(self, prefix, max_suggestions=10):

        if not prefix:
            return []
        

        normalized_prefix = normalize_phone(prefix)
        
        if not validate_phone(normalized_prefix):
            return []
        

        results = self.trie_manager.search_by_phone(normalized_prefix)
        

        suggestions = []
        for phone, data_list in results:
            for data in data_list:
                full_name = data['full_name']
                

                popularity = self.graph.calculate_popularity(phone)
                
                suggestions.append({
                    'phone': phone,
                    'full_name': full_name,
                    'popularity': popularity
                })
        

        suggestions.sort(key=lambda x: x['popularity'], reverse=True)
        
        return suggestions[:max_suggestions]
    
    def show_name_autocomplete(self, prefix):

        suggestions = self.autocomplete_names(prefix)
        
        if not suggestions:
            print(f"Nema autocomplete sugestija za '{prefix}'")
            return
        
        print(f"\nAutocomplete sugestije za '{prefix}*':")
        print("-" * 60)
        
        for i, suggestion in enumerate(suggestions, 1):
            print(f"{i}. {suggestion['name']}")
            print(f"   Puno ime: {suggestion['full_name']}")
            print(f"   Broj: {suggestion['phone']}")
            print(f"   Popularnost: {suggestion['popularity']:.2f}")
            print()
    
    def show_surname_autocomplete(self, prefix):

        suggestions = self.autocomplete_surnames(prefix)
        
        if not suggestions:
            print(f"Nema autocomplete sugestija za '{prefix}'")
            return
        
        print(f"\nAutocomplete sugestije za '{prefix}*':")
        print("-" * 60)
        
        for i, suggestion in enumerate(suggestions, 1):
            print(f"{i}. {suggestion['surname']}")
            print(f"   Puno ime: {suggestion['full_name']}")
            print(f"   Broj: {suggestion['phone']}")
            print(f"   Popularnost: {suggestion['popularity']:.2f}")
            print()
    
    def show_phone_autocomplete(self, prefix):

        suggestions = self.autocomplete_phones(prefix)
        
        if not suggestions:
            print(f"Nema autocomplete sugestija za '{prefix}'")
            return
        
        print(f"\nAutocomplete sugestije za '{prefix}*':")
        print("-" * 60)
        
        for i, suggestion in enumerate(suggestions, 1):
            print(f"{i}. {suggestion['phone']}")
            print(f"   Puno ime: {suggestion['full_name']}")
            print(f"   Popularnost: {suggestion['popularity']:.2f}")
            print()
    
    def autocomplete_menu(self):

        while True:
            print("\n=== AUTОCOMPLETE MENI ===")
            print("1. Autocomplete po imenu")
            print("2. Autocomplete po prezimenu")
            print("3. Autocomplete po broju telefona")
            print("4. Povratak na glavni meni")
            
            choice = input("\nIzaberite opciju (1-4): ").strip()
            
            if choice == '1':
                prefix = input("Unesite prefiks imena: ").strip()
                if prefix:
                    self.show_name_autocomplete(prefix)
            
            elif choice == '2':
                prefix = input("Unesite prefiks prezimena: ").strip()
                if prefix:
                    self.show_surname_autocomplete(prefix)
            
            elif choice == '3':
                prefix = input("Unesite prefiks broja telefona: ").strip()
                if prefix:
                    self.show_phone_autocomplete(prefix)
            
            elif choice == '4':
                break
            
            else:
                print("Neispravan izbor!")
