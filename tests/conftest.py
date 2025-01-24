import builtins

'''
Pytest ne montre pas les 'print statement' par default. La fonction suivante nous permet d'utiliser 'print'
dans les tests et de voir un output dans le terminal
'''


def pytest_runtest_setup(item):
    original_print = builtins.print

    def custom_print(*args, **kwargs):
        capsys = item.funcargs.get('capsys')
        if capsys:
            original_print(*args, **kwargs)  # Print to stdout
            captured = capsys.readouterr()  # Capture the output
            original_print(captured.out, end='')  # Display captured output
        else:
            original_print(*args, **kwargs)

    builtins.print = custom_print
