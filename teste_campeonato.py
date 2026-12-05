import time

import pytest
from selenium import webdriver

from paginas import ClassificacaoPage, TimePage


@pytest.fixture(scope="module")
def driver():
    navegador = webdriver.Chrome()
    navegador.maximize_window()
    yield navegador
    navegador.quit()


@pytest.fixture(scope="module")
def classificacao(driver):
    return ClassificacaoPage(driver).abrir()


@pytest.fixture(autouse=True)
def pausa():
    yield
    time.sleep(5)


def test_01_mudar_de_rodada(classificacao):
    jogos_antes = classificacao.numeros_dos_jogos()

    classificacao.selecionar_rodada(36)

    assert classificacao.rodada_selecionada() == "Rodada 36"
    assert classificacao.numeros_dos_jogos() != jogos_antes


def test_02_entrar_no_time_do_vasco(classificacao):
    pagina_time = classificacao.abrir_time("Vasco")

    assert "VASCO" in pagina_time.nome_do_time().upper()
    assert "/times/" in pagina_time.url_atual
    assert "Vasco" in pagina_time.titulo


def test_03_ver_historico_de_partidas_do_vasco(driver):
    pagina_time = TimePage(driver).abrir_historico()

    assert "tab=historico-de-partidas" in pagina_time.url_atual
    jogos = pagina_time.jogos()
    assert len(jogos) > 0, "nenhuma partida listada no histórico"
    assert all("VAS" in jogo for jogo in jogos), "há partida sem o Vasco no histórico"


def test_04_mostrar_a_serie_b(classificacao):
    classificacao.voltar_para_tabela()
    classificacao.ir_para_serie("Série B")

    assert "serie-b" in classificacao.url_atual
    assert "Série B" in classificacao.titulo

    classificacao.abrir_fase("1ª Fase")
    assert len(classificacao.nomes_dos_times()) > 0, "tabela da Série B vazia"
