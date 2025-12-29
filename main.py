import sys
from first_follow import compute_first, compute_follow
from read_utils import load_grammar_from_file
from parsing import parse, build_parsing_table

if __name__ == "__main__":
    fisier_gramatica = "gramatica.txt" 
    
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
        print("Gramatica furnizată NU este LL(1).")
    except SyntaxError as e:
        print(f"\n[!] EROARE SINTACTICĂ: {e}")