import sys

# ==============================================================================
# PARTEA 1: CITIRE ȘI PARSARE FIȘIER
# ==============================================================================

def load_grammar_from_file(filename):
    grammar = {}
    start_symbol = None

    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line: 
                    continue 

                if '->' not in line:
                    raise ValueError(f"Linie invalidă (lipsește '->'): {line}")
                
                lhs, rhs = line.split('->', 1)
                lhs = lhs.strip()
                rhs = rhs.strip()

                
                if start_symbol is None: # Setăm simbolul de start ca fiind primul neterminal întâlnit
                    start_symbol = lhs

                if lhs not in grammar:
                    grammar[lhs] = []

                # Separăm alternativele prin '|'
                alternatives = rhs.split('|')
                for alt in alternatives:
                    # Separăm simbolurile prin spațiu (ex: "a A" -> ['a', 'A'])
                    symbols = alt.strip().split()
                    
                    # Dacă linia e goală după split, înseamnă epsilon (sau eroare)
                    # Aici presupunem că userul scrie explicit 'epsilon'
                    if not symbols:
                        symbols = ['epsilon']
                        
                    grammar[lhs].append(symbols)
                    
        return grammar, start_symbol

    except FileNotFoundError:
        print(f"Eroare: Fișierul '{filename}' nu a fost găsit.")
        sys.exit(1)

# ==============================================================================
# PARTEA 2: ALGORITMI FIRST & FOLLOW 
# ==============================================================================

def get_first_of_sequence(sequence, first_sets):
    result = set()
    all_epsilon = True
    
    if not sequence: 
        result.add('epsilon')
        return result

    for symbol in sequence:
        if symbol == 'epsilon': #trec la urmatorul simbol
            continue  
        if symbol not in first_sets: #e terminal
            result.add(symbol)
            all_epsilon = False
            break
        
        # e neterminal
        symbol_first = first_sets[symbol] #obțin FIRST(symbol)
        result.update(symbol_first - {'epsilon'})
        if 'epsilon' not in symbol_first: #am gasit un simbol care nu generează epsilon, am terminat
            all_epsilon = False
            break
            
    if all_epsilon:
        result.add('epsilon')
    return result

def compute_first(grammar, non_terminals):
    # initializare 
    first = {nt: set() for nt in non_terminals}
    for nt in grammar: 
        for production in grammar[nt]:
            if production[0] not in non_terminals: # daca primul simbol e terminal sau epsilon
                first[nt].add(production[0])

    while True:
        changed = False
        for nt in grammar:
            #calculez FIRST pentru fiecare productie a neterminalului curent
            #ex: A -> Ba, B e neterminal deci caut FIRST(B)
            for production in grammar[nt]:
                rhs_first = get_first_of_sequence(production, first)
                if not rhs_first.issubset(first[nt]): #daca s-au adaugat noi simboluri
                    first[nt].update(rhs_first)
                    changed = True
        if not changed: #nu s-au mai facut schimbari, am terminat
            break
    return first

def compute_follow(grammar, start_symbol, first_sets):
    follow = {nt: set() for nt in grammar}
    follow[start_symbol].add('$') 
    
    while True:
        changed = False
        for nt_A in grammar:
            for production in grammar[nt_A]:
                for i, symbol_B in enumerate(production):
                    if symbol_B in grammar: # Dacă e neterminal
                        beta = production[i+1:]
                        if beta:
                            first_beta = get_first_of_sequence(beta, first_sets)
                        else:
                            first_beta = {'epsilon'}
                            
                        # Regula 1
                        traj_add = first_beta - {'epsilon'}
                        if not traj_add.issubset(follow[symbol_B]):
                            follow[symbol_B].update(traj_add)
                            changed = True
                            
                        # Regula 2
                        if 'epsilon' in first_beta:
                            if not follow[nt_A].issubset(follow[symbol_B]):
                                follow[symbol_B].update(follow[nt_A])
                                changed = True
        if not changed:
            break
    return follow

# ==============================================================================
# PARTEA 3: CONSTRUIRE TABEL ȘI ANALIZĂ
# ==============================================================================

def add_to_table(table, nt, term, prod):
    if term in table[nt]:
        existing = table[nt][term]
        if existing != prod:
            raise ValueError(f"CONFLICT la M[{nt}, {term}]: regulile {existing} vs {prod}")
    table[nt][term] = prod

def build_parsing_table(grammar, first, follow):
    parsing_table = {} 
    
    for nt in grammar:
        parsing_table[nt] = {}
        for production in grammar[nt]:
            first_alpha = get_first_of_sequence(production, first)
            
            # 1. Pentru terminale din FIRST
            for terminal in first_alpha:
                if terminal != 'epsilon':
                    add_to_table(parsing_table, nt, terminal, production)
            
            # 2. Pentru epsilon (folosind FOLLOW)
            if 'epsilon' in first_alpha:
                for b in follow[nt]:
                    add_to_table(parsing_table, nt, b, production)
                    
    return parsing_table

def parse(input_seq, table, start_node):
    stack = ['$', start_node]
    cursor = 0
    output_productions = []
    
    print(f"\n{'STIVA':<20} {'INTRARE':<20} {'ACTIUNE'}")
    print("-" * 60)

    while len(stack) > 0:
        top = stack[-1]
        
        # Gestionare citire dincolo de lungimea șirului (doar $)
        current_input = input_seq[cursor] if cursor < len(input_seq) else '$'
        
        stack_str = "".join(stack)
        input_str = "".join(input_seq[cursor:])
        
        # Cazul ACCEPT
        if top == '$' and current_input == '$':
            print(f"{stack_str:<20} {input_str:<20} ACCEPT")
            return output_productions

        # Cazul Potrivire Terminal
        if top == current_input:
            print(f"{stack_str:<20} {input_str:<20} Potrivire '{top}'")
            stack.pop()
            cursor += 1
        
        # Cazul Expandare Neterminal
        elif top in table and current_input in table[top]:
            production = table[top][current_input]
            prod_str = "".join(production)
            print(f"{stack_str:<20} {input_str:<20} Producție {top} -> {prod_str}")
            
            output_productions.append(f"{top} -> {prod_str}")
            stack.pop()
            
            if production != ['epsilon']:
                for symbol in reversed(production):
                    stack.append(symbol)
        
        # Cazul EROARE
        else:
            expected = list(table.get(top, {}).keys())
            raise SyntaxError(f"Eroare la simbolul '{current_input}'. Pentru neterminalul '{top}' așteptam unul dintre: {expected}")

    return output_productions

# ==============================================================================
# MAIN
# ==============================================================================
if __name__ == "__main__":
    # Numele fișierului cu gramatica
    fisier_gramatica = "gramatica.txt" 
    
    # Secvența de intrare (trebuie să corespundă cu terminalele din fișier)
    raw_input = input("Introduceți secvența de intrare (simboluri separate prin spațiu): ")
    input_sequence = raw_input.strip().split() + ['$']

    print(f">> Încărcare gramatică din '{fisier_gramatica}'...")
    grammar, start_symbol = load_grammar_from_file(fisier_gramatica)
    
    # Identificare Neterminale și Terminale
    non_terminals = list(grammar.keys())
    terminals = set()
    for prods in grammar.values():
        for p in prods:
            for symbol in p:
                if symbol not in non_terminals and symbol != 'epsilon':
                    terminals.add(symbol)
    terminals.add('$')
    
    print(f"   Neterminale: {non_terminals}")
    print(f"   Terminale: {terminals}")
    print(f"   Simbol Start: {start_symbol}")

    print("\n1. Calcul FIRST...")
    first_sets = compute_first(grammar, non_terminals)
    for k, v in first_sets.items(): print(f"   FIRST({k}) = {v}")
    
    print("\n2. Calcul FOLLOW...")
    follow_sets = compute_follow(grammar, start_symbol, first_sets)
    for k, v in follow_sets.items(): print(f"   FOLLOW({k}) = {v}")

    print("\n3. Verificare LL(1) și Construire Tabel...")
    try:
        table = build_parsing_table(grammar, first_sets, follow_sets)
        print("   Tabel construit cu succes (Gramatica este LL(1)).")
        
        print(f"\n4. Analiză Secvență: {input_sequence}")
        rezultat = parse(input_sequence, table, start_symbol)
        
        print("\n>> REZULTAT FINAL (Șirul producțiilor):")
        for r in rezultat:
            print(r)
            
    except ValueError as e:
        print(f"\n[!] EROARE DE VALIDARE: {e}")
        print("Gramatica furnizată NU este LL(1) din cauza conflictelor.")
    except SyntaxError as e:
        print(f"\n[!] EROARE SINTACTICĂ: {e}")