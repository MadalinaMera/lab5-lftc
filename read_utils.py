import sys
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
                    raise ValueError(f"Linie invalida (lipseste '->'): {line}")
                
                lhs, rhs = line.split('->', 1)
                lhs = lhs.strip()
                rhs = rhs.strip()

                if start_symbol is None: #nu am dat default simbol de start, implicit e primul
                    start_symbol = lhs
                
                if lhs not in grammar:
                    grammar[lhs] = []

                productions = [prod.strip() for prod in rhs.split('|')]
                
                for production in productions:
                    symbols = production.split()
                    grammar[lhs].append(symbols)

        return grammar, start_symbol
    except FileNotFoundError:
        raise FileNotFoundError(f"Fisierul '{filename}' nu a fost gasit.")
    
def load_input_from_fip(filename):
    input_sequence = []
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            
            # sar peste header
            for line in lines[1:]:
                line = line.strip()
                if not line:
                    continue
                
                parts = line.split()
                # [Atom, Code, Name, Position]
                if len(parts) >= 3:
                    token_name = parts[2]
                    input_sequence.append(token_name)
                else:
                    print(f"Linie incompleta in FIP: {line}")
                    
        # marcatorul de sfarsit
        input_sequence.append('$')
        return input_sequence

    except FileNotFoundError:
        print(f"Eroare: Fisierul '{filename}' nu a fost gasit.")
        sys.exit(1)