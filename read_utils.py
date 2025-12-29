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
