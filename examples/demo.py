from automata_extensions.fa import ExtendedDFA

if __name__ == '__main__':
    d = ExtendedDFA(states={'a', 'b', 'c'}, input_symbols={'0'},
                    transitions={'a': {'0': 'b'}, 'b': {'0': 'b'}, 'c': {'0': 'c'}},
                    initial_state='a', final_states={'b'})
    print('Accessibles :', d.accessible_states())
    print('Utiles :', d.useful_states())
    print('Émondé :', d.trim().states)
