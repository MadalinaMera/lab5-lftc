from first_follow import get_first_from_production
def parse(input_seq, table, start_symbol):
    stack = ['$',start_symbol]
    cursor = 0
    output = []

    #print(f"\n{'STIVA':<20} {'INTRARE':<20} {'ACTIUNE'}")
    #print("-" * 60)

    while len(stack) > 0:
        top = stack[-1]

        if cursor < len(input_seq):
            current_input = input_seq[cursor]
        else:
            current_input = '$'
        
        stack_string = "".join(stack)
        input_string = "".join(input_seq[cursor:])

        #ACCEPT
        if top == '$' and current_input == "$":
            #print(f"{stack_string:<20} {input_string:<20} ACCEPT")
            return output
        
        #Match - pop terminal
        if top == current_input:
            #print(f"{stack_string:<20} {input_string:<20} POP '{top}'")
            stack.pop()
            cursor += 1
        #EXPAND - push production
        elif top in table and current_input in table[top]:
            production = table[top][current_input]
            prod_string = ' '.join(production)
            #print(f"{stack_string:<20} {input_string:<20} Productie {top} -> {prod_string}")
            output.append(f"{top} -> {prod_string}")
            stack.pop()
            if production != ['epsilon']:
                for symbol in reversed(production):
                    stack.append(symbol)
        #EROARE
        else:
            expected = list(table.get(top, {}).keys())
            raise SyntaxError(f"Eroare la simbolul '{current_input}'. Pentru neterminalul '{top}' se asteapta unul dintre: {expected}")
    
    return output


def add_to_table(parsing_table, nonterminal, terminal, production):
    if terminal in parsing_table[nonterminal]:
        existing_production = parsing_table[nonterminal][terminal]
        if existing_production != production:
            raise ValueError(f"Conflict: M[{nonterminal}, {terminal}]: existing production {existing_production}, new production {production}")
    parsing_table[nonterminal][terminal] = production

def build_parsing_table(grammar, first,follow):
    parsing_table = {}
    for nt in grammar.keys():
        parsing_table[nt] = {}
        for production in grammar[nt]:
            #pun regula p in M(X,a) daca a apartine FIRST(alpha)
            first_alpha = get_first_from_production(production, first)
            for terminal in first_alpha:
                if terminal != 'epsilon':
                    add_to_table(parsing_table,nt,terminal,production)
            
            #daca epsilon apartine FIRST(alpha) pun regula in M(X,a) pentru fiecare a care apartine lui FOLLOW(X)
            if 'epsilon' in first_alpha:
                for terminal in follow[nt]:
                    add_to_table(parsing_table,nt,terminal,production)

    return parsing_table

