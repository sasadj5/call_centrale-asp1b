from difflib import SequenceMatcher
from utils import normalize_phone, validate_phone


class DidYouMeanManager:
    def __init__(self, trie_manager, graph=None):
        self.trie_manager = trie_manager
        self.graph = graph
    
    def levenshtein_distance(self, s1, s2):

        if len(s1) < len(s2):
            return self.levenshtein_distance(s2, s1)
        
        if len(s2) == 0:
            return len(s1)
        
        previous_row = list(range(len(s2) + 1))
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1 != c2)
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row
        
        return previous_row[-1]
    
    def similarity_score(self, s1, s2):

        if not s1 or not s2:
            return 0
        
        # Koristi SequenceMatcher za bolju preciznost
        matcher = SequenceMatcher(None, s1.lower(), s2.lower())
        return matcher.ratio()
    
    def suggest_similar_phones(self, input_phone, max_suggestions=5):

        normalized_input = normalize_phone(input_phone)
        
        if not validate_phone(normalized_input):
            return []
        

        if self.graph:
            all_phones = [(phone, [{'phone': phone, 'full_name': node.full_name}]) 
                         for phone, node in self.graph.nodes.items()]
        elif self.trie_manager:

            all_phones = self.trie_manager.get_all_phones()
        else:
            return []
        

        similarities = []
        for phone, data_list in all_phones:
            similarity = self.similarity_score(normalized_input, phone)
            if similarity > 0.3:
                similarities.append((phone, similarity, data_list))
        

        similarities.sort(key=lambda x: x[1], reverse=True)
        

        suggestions = []
        for phone, similarity, data_list in similarities[:max_suggestions]:
            suggestions.append({
                'phone': phone,
                'similarity': similarity,
                'data': data_list[0] if data_list else None
            })
        
        return suggestions
    
    def suggest_similar_names(self, input_name, max_suggestions=5):

        if not input_name:
            return []
        

        all_names = self.trie_manager.names_trie.get_all_words()
        

        similarities = []
        for name, data_list in all_names:
            similarity = self.similarity_score(input_name, name)
            if similarity > 0.3:
                similarities.append((name, similarity, data_list))
        

        similarities.sort(key=lambda x: x[1], reverse=True)
        

        suggestions = []
        for name, similarity, data_list in similarities[:max_suggestions]:
            suggestions.append({
                'name': name,
                'similarity': similarity,
                'data': data_list[0] if data_list else None
            })
        
        return suggestions
    
    def suggest_similar_surnames(self, input_surname, max_suggestions=5):

        if not input_surname:
            return []
        

        all_surnames = self.trie_manager.surnames_trie.get_all_words()
        

        similarities = []
        for surname, data_list in all_surnames:
            similarity = self.similarity_score(input_surname, surname)
            if similarity > 0.3:
                similarities.append((surname, similarity, data_list))
        

        similarities.sort(key=lambda x: x[1], reverse=True)
        

        suggestions = []
        for surname, similarity, data_list in similarities[:max_suggestions]:
            suggestions.append({
                'surname': surname,
                'similarity': similarity,
                'data': data_list[0] if data_list else None
            })
        
        return suggestions
    
    def show_phone_suggestions(self, input_phone):

        suggestions = self.suggest_similar_phones(input_phone)
        
        if not suggestions:
            print(f"Nema sličnih brojeva za '{input_phone}'")
            return
        
        print(f"\nDa li ste mislili na:")
        print("-" * 50)
        
        for i, suggestion in enumerate(suggestions, 1):
            phone = suggestion['phone']
            similarity = suggestion['similarity']
            data = suggestion['data']
            
            print(f"{i}. Broj: {phone}")
            if data:
                print(f"   Ime: {data['full_name']}")
            print(f"   Sličnost: {similarity:.2%}")
            print()
    
    def show_name_suggestions(self, input_name):

        suggestions = self.suggest_similar_names(input_name)
        
        if not suggestions:
            print(f"Nema sličnih imena za '{input_name}'")
            return
        
        print(f"\nDa li ste mislili na:")
        print("-" * 50)
        
        for i, suggestion in enumerate(suggestions, 1):
            name = suggestion['name']
            similarity = suggestion['similarity']
            data = suggestion['data']
            
            print(f"{i}. Ime: {name}")
            if data:
                print(f"   Broj: {data['phone']}")
                print(f"   Puno ime: {data['full_name']}")
            print(f"   Sličnost: {similarity:.2%}")
            print()
    
    def show_surname_suggestions(self, input_surname):

        suggestions = self.suggest_similar_surnames(input_surname)
        
        if not suggestions:
            print(f"Nema sličnih prezimena za '{input_surname}'")
            return
        
        print(f"\nDa li ste mislili na:")
        print("-" * 50)
        
        for i, suggestion in enumerate(suggestions, 1):
            surname = suggestion['surname']
            similarity = suggestion['similarity']
            data = suggestion['data']
            
            print(f"{i}. Prezime: {surname}")
            if data:
                print(f"   Broj: {data['phone']}")
                print(f"   Puno ime: {data['full_name']}")
            print(f"   Sličnost: {similarity:.2%}")
            print()
    
    def check_and_suggest(self, search_type, search_term):

        if search_type == 'phone':
            normalized = normalize_phone(search_term)
            if not validate_phone(normalized):
                print("Neispravan format broja!")
                return False
            

            exists, data = self.trie_manager.phones_trie.search(normalized)
            if exists:
                return True
            

            self.show_phone_suggestions(search_term)
            return False
        
        elif search_type == 'name':

            exists, data = self.trie_manager.names_trie.search(search_term.lower())
            if exists:
                return True
            

            self.show_name_suggestions(search_term)
            return False
        
        elif search_type == 'surname':

            exists, data = self.trie_manager.surnames_trie.search(search_term.lower())
            if exists:
                return True
            

            self.show_surname_suggestions(search_term)
            return False
        
        return False
