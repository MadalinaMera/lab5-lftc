def get_first_from_production(production, firsts):
    '''
    productia este A -> X1 X2 ... Xn
    calculez FIRST(X1), FIRST(X2), ..., FIRST(Xn) si le concatenez
    daca am FIRST(Xi) care contine epsilon, trec la Xi+1
    daca ajung la Xn si toate contin epsilon, atunci adaug epsilon in rezultat
    daca nu ar avea toate epsilon, atunci ma opresc la primul care nu are epsilon
    '''
    result = set()
    all_epsilon = True

    for symbol in production:
        if symbol == 'epsilon':
            continue
        if symbol not in firsts:  #daca e terminal
            result.add(symbol)
            all_epsilon = False
            break
        else:  #daca e neterminal
            #vreau sa obtin FIRST(neterminal)
            first_non_terminal = firsts[symbol]
            result.update(first_non_terminal - {'epsilon'}) #scot epsilon MOMENTAN
            if 'epsilon' not in first_non_terminal: #am gasit un simbol care nu genereaza epsilon, ma opresc
                all_epsilon = False
                break
    
    #care e faza cu scos epsilon si adaugat inapoi?
    #exemplu: A -> B C, FIRST(B) = {b, epsilon}, FIRST(C) = {c}
    #daca nu scot epsilon din FIRST(B), atunci as avea FIRST(A) = {b, epsilon, c}
    #dar corect e FIRST(A) = {b, c}

    #daca era A->B, FIRST(B) = {b, epsilon}, atunci FIRST(A) = {b, epsilon}
    #deci trebuie sa adaug inapoi epsilon daca toate simbolurile pot genera epsilon
    if all_epsilon:
        result.add('epsilon')
    return result

def compute_first(grammar,non_terminals):
    firsts = {}
    for nt in non_terminals:
        firsts[nt] = set()

    for nt in grammar.keys():
        for production in grammar[nt]:
            if production[0] not in non_terminals: #daca primul simbol e terminal
                firsts[nt].add(production[0])

    while True:
        changed = False
        for nt in grammar.keys():
            #calculez FIRST pentru fiecare productie a neterminalului curent
            for production in grammar[nt]:
                rhs_first = get_first_from_production(production,firsts)
                if not rhs_first.issubset(firsts[nt]): #rhs_first not a subset of first[nt] => 
                    firsts[nt].update(rhs_first)  #sau adaugat simboluri noi, deci le adaug in first
                    changed = True #s-a modificat fata de pasul anterior
        if not changed:
            break
    return firsts

def compute_follow(grammar, start_symbol, firsts):
    follow = {}
    for nt in grammar.keys():
        follow[nt] = set()
    
    follow[start_symbol].add('$')

    while True:
        changed = False
        for A in grammar.keys():
            for production in grammar[A]:
                for i, B in enumerate(production):
                    if B in grammar.keys(): #avem neterminal in prod
                        beta = production[i+1:] #tot ce e dupa neterminal
                        if beta:
                            first_beta = get_first_from_production(beta, firsts)
                        else:
                            first_beta = {'epsilon'}

                        #regula 1
                        to_add = first_beta - {'epsilon'}
                        if not to_add.issubset(follow[B]):
                            follow[B].update(to_add)
                            changed = True
                        
                        #regula 2
                        if 'epsilon' in first_beta:
                            if not follow[A].issubset(follow[B]):
                                follow[B].update(follow[A])
                                changed = True
        if not changed:
            break
    return follow