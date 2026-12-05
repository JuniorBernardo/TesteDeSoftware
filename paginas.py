from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

URL_SERIE_A_2026 = ("https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2026")
TIMEOUT = 30


class BasePage:
    BANNER_COOKIES = (By.CSS_SELECTOR, "body > div:nth-of-type(2) > div > button:first-of-type")

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, TIMEOUT)

    def abrir_url(self, url):
        self.driver.get(url)
        self.aceitar_cookies()

    def aceitar_cookies(self):
        try:
            botao = WebDriverWait(self.driver, 8).until(
                EC.element_to_be_clickable(self.BANNER_COOKIES)
            )
            botao.click()
            WebDriverWait(self.driver, 8).until(EC.invisibility_of_element(botao))
        except TimeoutException:
            pass

    def esperar_presente(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))

    def esperar_visivel(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def clicar(self, locator):
        elemento = self.wait.until(EC.element_to_be_clickable(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", elemento)
        elemento.click()

    @property
    def titulo(self):
        return self.driver.title

    @property
    def url_atual(self):
        return self.driver.current_url


class TimePage(BasePage):

    NOME_DO_TIME = (By.TAG_NAME, "h1")
    ABA_HISTORICO = (By.XPATH, "//a[normalize-space()='Histórico de partidas']")
    JOGOS = (By.CSS_SELECTOR, "[class*='gameCardContainer']")

    def nome_do_time(self):
        return self.esperar_visivel(self.NOME_DO_TIME).text

    def abrir_historico(self):
        self.clicar(self.ABA_HISTORICO)
        self.wait.until(EC.url_contains("tab=historico-de-partidas"))
        self.esperar_presente(self.JOGOS)
        self.driver.execute_script("window.scrollBy(0, 450)")
        return self

    def jogos(self):
        return [e.text for e in self.driver.find_elements(*self.JOGOS)]


class ClassificacaoPage(BasePage):
    LINHAS_CLASSIFICACAO = (By.XPATH, "(//main//table)[1]//tbody//tr")
    NOMES_DOS_TIMES = (By.XPATH, "(//main//table)[1]//tbody//tr//td//a/strong")
    SELECT_RODADA = (By.CSS_SELECTOR, "aside select")
    NUMEROS_DOS_JOGOS = (By.CSS_SELECTOR, "aside [class*='numberGame']")

    def abrir(self, url=URL_SERIE_A_2026):
        self.abrir_url(url)
        self.esperar_presente(self.LINHAS_CLASSIFICACAO)
        self.driver.execute_script("window.scrollBy(0, 450)")
        return self

    def nomes_dos_times(self):
        self.esperar_presente(self.NOMES_DOS_TIMES)
        return [e.text for e in self.driver.find_elements(*self.NOMES_DOS_TIMES)]

    def abrir_time(self, nome_parcial):
        self.clicar((By.XPATH, f"(//main//table)[1]//tbody//tr//td//a[contains(., '{nome_parcial}')]",))
        pagina = TimePage(self.driver)
        pagina.wait.until(EC.url_contains("/futebol-brasileiro/times/"))
        return pagina

    def _select_rodada(self):
        return Select(self.esperar_presente(self.SELECT_RODADA))

    def rodada_selecionada(self):
        return self._select_rodada().first_selected_option.text

    def numeros_dos_jogos(self):
        self.esperar_presente(self.NUMEROS_DOS_JOGOS)
        return [e.text for e in self.driver.find_elements(*self.NUMEROS_DOS_JOGOS)]

    def selecionar_rodada(self, numero):
        jogos_antes = self.numeros_dos_jogos()
        self._select_rodada().select_by_value(str(numero))
        self.wait.until(lambda _d: self.numeros_dos_jogos() != jogos_antes)

    def voltar_para_tabela(self):
        for _ in range(3):
            if "/times/" not in self.url_atual:
                break
            self.driver.back()
        self.esperar_presente(self.LINHAS_CLASSIFICACAO)
        return self

    def ir_para_serie(self, nome):
        self.clicar((By.XPATH, f"//main//a[normalize-space()='{nome}']"))
        self.wait.until(EC.url_contains(nome.lower().replace("é", "e").replace(" ", "-")))
        return self

    def abrir_fase(self, nome):
        self.clicar((By.XPATH, f"//main//a[normalize-space()='{nome}']"))
        self.esperar_presente(self.LINHAS_CLASSIFICACAO)
        return self
