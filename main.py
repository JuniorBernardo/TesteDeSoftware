import sys

sys.dont_write_bytecode = True

import pytest


class Relatorio:

    def __init__(self):
        self.sucessos = 0
        self.falhas = 0

    def pytest_runtest_logreport(self, report):
        preparo_falhou = report.when == "setup" and report.failed
        if report.when != "call" and not preparo_falhou:
            return

        nome = report.nodeid.split("::")[-1].split("_", 2)[2].replace("_", " ")
        if report.passed:
            self.sucessos += 1
            print(f"SUCESSO  {nome}")
        else:
            self.falhas += 1
            print(f"FALHA    {nome}")
            erro = getattr(report.longrepr, "reprcrash", None)
            print(f"         motivo: {erro.message if erro else report.longrepr}")

    def pytest_sessionfinish(self):
        total = self.sucessos + self.falhas
        print(f"\n{self.sucessos} de {total} testes passaram.")


if __name__ == "__main__":
    print("Iniciando testes...\n")
    sys.exit(pytest.main(
        ["teste_campeonato.py", "-p", "no:terminal", "-p", "no:cacheprovider"],
        plugins=[Relatorio()],
    ))
