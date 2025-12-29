import sys
from first_follow import compute_first, compute_follow
from read_utils import load_grammar_from_file, load_input_from_fip
from parsing import parse, build_parsing_table

if __name__ == "__main__":
    fisier_gramatica = "gramatica.txt"
    # Numele fișierelor tale încărcate
    fisier_fip = "FIP1.csv"

    print(f">> 1. Încărcare gramatică din '{fisier_gramatica}'...")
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
    
    print(f"   Simbol Start: {start_symbol}")

    print("\n>> 2. Calcul Mulțimi (Implementare Nerecursivă)...")
    first_sets = compute_first(grammar, non_terminals)
    follow_sets = compute_follow(grammar, start_symbol, first_sets)
    print("\n>> 3. Construire Tabel de Analiză...")
    try:
        table = build_parsing_table(grammar, first_sets, follow_sets)
        print("   Validare OK: Gramatica este LL(1).")
        
        print(f"\n>> 4. Încărcare FIP din '{fisier_fip}'")
        input_sequence = load_input_from_fip(fisier_fip)
        
        print(f"   Secvența de intrare (Tokeni): {input_sequence}")
        
        print("\n>> 5. Rulare Analiză Sintactică...")
        rezultat = parse(input_sequence, table, start_symbol)
        
        print("\n>> REZULTAT: Program acceptat sintactic!")
        with open("output.txt", 'w', encoding='utf-8') as out_file:
            for line in rezultat:
                out_file.write(line + "\n")

        
    except ValueError as e:
        print(f"\n[!] EROARE DE DATE: {e}")
    except SyntaxError as e:
        print(f"\n[!] EROARE SINTACTICĂ: {e}")