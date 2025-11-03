class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end_of_word = False
        self.data = []


class Trie:
    def __init__(self):
        self.root = TrieNode()
    
    def insert(self, word, data=None):

        word = word.lower()
        node = self.root
        
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        
        node.is_end_of_word = True
        if data is not None:
            node.data.append(data)
    
    def search(self, word):

        word = word.lower()
        node = self.root
        
        for char in word:
            if char not in node.children:
                return False, []
            node = node.children[char]
        
        return node.is_end_of_word, node.data
    
    def starts_with(self, prefix):

        prefix = prefix.lower()
        node = self.root
        
        for char in prefix:
            if char not in node.children:
                return False
            node = node.children[char]
        
        return True
    
    def get_all_with_prefix(self, prefix):

        prefix = prefix.lower()
        node = self.root
        

        for char in prefix:
            if char not in node.children:
                return []
            node = node.children[char]
        

        results = []
        self._collect_words(node, prefix, results)
        return results
    
    def _collect_words(self, node, current_word, results):

        if node.is_end_of_word:
            results.append((current_word, node.data))
        
        for char, child_node in node.children.items():
            self._collect_words(child_node, current_word + char, results)
    
    def get_all_words(self):

        results = []
        self._collect_words(self.root, "", results)
        return results


class PhoneTrieManager:

    
    def __init__(self):
        self.names_trie = Trie()
        self.surnames_trie = Trie()
        self.phones_trie = Trie()
    
    def add_contact(self, phone, full_name):

        from utils import split_name
        
        first_name, last_name = split_name(full_name)
        

        self.names_trie.insert(first_name, {'phone': phone, 'full_name': full_name})
        self.surnames_trie.insert(last_name, {'phone': phone, 'full_name': full_name})
        self.phones_trie.insert(phone, {'phone': phone, 'full_name': full_name})
    
    def search_by_name(self, name_prefix):

        return self.names_trie.get_all_with_prefix(name_prefix)
    
    def search_by_surname(self, surname_prefix):

        return self.surnames_trie.get_all_with_prefix(surname_prefix)
    
    def search_by_phone(self, phone_prefix):

        return self.phones_trie.get_all_with_prefix(phone_prefix)
    
    def get_all_phones(self):

        return self.phones_trie.get_all_words()
