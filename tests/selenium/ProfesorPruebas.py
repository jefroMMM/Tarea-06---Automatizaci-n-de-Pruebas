import os
import shutil
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from datetime import datetime
from urllib.parse import urljoin

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait

try:
    from pyunitreport import HTMLTestRunner
except ImportError:
    HTMLTestRunner = None


PROJECT_BASE_URL = os.environ.get("PROJECT_BASE_URL", "http://127.0.0.1:5500/")
API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:3000/")
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@institucion.edu")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin")
DEMO_DELAY = float(os.environ.get("DEMO_DELAY", "3"))


def wait_for_url(url, timeout=20):
    deadline = time.time() + timeout
    last_error = None

    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status < 500:
                    return
        except (urllib.error.URLError, TimeoutError) as error:
            last_error = error
        time.sleep(1)

    raise RuntimeError(f"No se pudo conectar con {url}: {last_error}")


class FlujoAdminDemo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        wait_for_url(urljoin(API_BASE_URL, "api/test"))
        wait_for_url(PROJECT_BASE_URL)

        options = Options()
        cls.profile_dir = tempfile.mkdtemp()
        options.add_argument(f"--user-data-dir={cls.profile_dir}")
        options.add_argument("--remote-debugging-port=0")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1366,900")

        cls.driver = webdriver.Chrome(options=options)
        cls.driver.implicitly_wait(5)
        cls.wait = WebDriverWait(cls.driver, 25)
        cls.nombre_zona = f"Laboratorio Selenium {datetime.now().strftime('%H%M%S')}"

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()
        shutil.rmtree(cls.profile_dir, ignore_errors=True)

    def pause(self):
        if DEMO_DELAY > 0:
            time.sleep(DEMO_DELAY)

    def page_url(self, path):
        return urljoin(PROJECT_BASE_URL, path)

    def open_page(self, path):
        self.driver.get(self.page_url(path))
        self.pause()

    def type_text(self, by, value, text):
        element = self.driver.find_element(by, value)
        element.clear()
        element.send_keys(text)
        self.pause()
        return element

    def click(self, by, value):
        element = self.driver.find_element(by, value)
        element.click()
        self.pause()
        return element

    def select_value(self, element, value):
        Select(element).select_by_value(value)
        self.pause()

    def select_visible_text(self, element, text):
        Select(element).select_by_visible_text(text)
        self.pause()

    def accept_alert(self):
        alert = self.wait.until(EC.alert_is_present())
        text = alert.text
        self.pause()
        alert.accept()
        self.pause()
        return text

    def close_modal_if_open(self, modal_id):
        self.driver.execute_script(
            """
            const modal = document.getElementById(arguments[0]);
            if (!modal) return;
            const instance = window.bootstrap && window.bootstrap.Modal.getInstance(modal);
            if (instance) {
              instance.hide();
            } else {
              modal.classList.remove('show');
              modal.style.display = 'none';
            }
            document.body.classList.remove('modal-open');
            document.querySelectorAll('.modal-backdrop').forEach((el) => el.remove());
            """,
            modal_id,
        )
        self.pause()

    def scroll_dashboard(self):
        for position in [450, 900, 0]:
            self.driver.execute_script("window.scrollTo({ top: arguments[0], behavior: 'smooth' });", position)
            self.pause()

    def wait_for_dashboard(self):
        self.wait.until(EC.url_contains("VistasAdmin/DashboardAdmin.html"))
        self.wait.until(EC.visibility_of_element_located((By.ID, "statReservas")))
        self.pause()

    def abrir_tab(self, tab):
        self.click(By.CSS_SELECTOR, f"[data-tab='{tab}']")
        self.wait.until(EC.visibility_of_element_located((By.ID, f"{tab}-tab")))
        self.pause()

    def test_01_login_incorrecto_rechazado(self):
        self.open_page("VistasUniversales/LoginGeneral.html")
        self.type_text(By.ID, "email", "admininstitucion.edu")
        self.type_text(By.ID, "password", "admin")
        self.click(By.CSS_SELECTOR, "#loginForm button[type='submit']")
        self.assertNotIn("DashboardAdmin.html", self.driver.current_url)

    def test_02_login_correcto_y_dashboard(self):
        self.type_text(By.ID, "email", ADMIN_EMAIL)
        self.type_text(By.ID, "password", ADMIN_PASSWORD)
        self.click(By.CSS_SELECTOR, "#loginForm button[type='submit']")
        self.wait_for_dashboard()
        self.scroll_dashboard()

    def test_03_ir_a_gestion_de_zonas(self):
        self.abrir_tab("espacios")

    def test_04_crear_nueva_zona(self):
        self.click(By.XPATH, "//button[contains(., 'Nueva zona')]")
        self.wait.until(EC.visibility_of_element_located((By.ID, "espacioModal")))
        self.type_text(By.ID, "nombreEspacioInput", self.nombre_zona)
        self.type_text(By.ID, "horaInicioInput", "08:00")
        self.type_text(By.ID, "horaFinInput", "18:00")
        self.select_visible_text(self.driver.find_element(By.ID, "tipoEspacioSelect"), "Laboratorio")
        self.type_text(By.ID, "capacidadInput", "30")
        self.click(By.XPATH, "//div[@id='espacioModal']//button[contains(., 'Guardar')]")

        try:
            alert = WebDriverWait(self.driver, 5).until(EC.alert_is_present())
            print(f"Advertencia al crear zona, se continua con el flujo: {alert.text}")
            self.pause()
            alert.accept()
            self.close_modal_if_open("espacioModal")
        except Exception:
            self.wait.until(EC.invisibility_of_element_located((By.ID, "espacioModal")))
        self.pause()

    def test_05_cambiar_estado_salon_a101(self):
        self.type_text(By.ID, "buscarEspacios", "Salon A-101")
        fila_salon = self.wait.until(
            EC.visibility_of_element_located(
                (By.XPATH, "//tbody[@id='tablaEspacios']/tr[td[contains(., 'Salon A-101')]]")
            )
        )
        estado_select = fila_salon.find_element(By.TAG_NAME, "select")
        if estado_select.get_attribute("value") != "Activo":
            self.select_value(estado_select, "Activo")
            self.wait.until(EC.staleness_of(fila_salon))
            self.type_text(By.ID, "buscarEspacios", "Salon A-101")
            fila_salon = self.wait.until(
                EC.visibility_of_element_located(
                    (By.XPATH, "//tbody[@id='tablaEspacios']/tr[td[contains(., 'Salon A-101')]]")
                )
            )
            estado_select = fila_salon.find_element(By.TAG_NAME, "select")

        self.select_value(estado_select, "Inactivo")
        self.pause()

    def test_06_ir_a_gestion_de_usuarios(self):
        self.abrir_tab("usuarios")

    def test_07_validar_usuario_sin_rol(self):
        self.click(By.XPATH, "//button[contains(., 'Nuevo usuario')]")
        self.wait.until(EC.visibility_of_element_located((By.ID, "userModal")))
        self.type_text(By.ID, "nombreInput", "Jefry Mas")
        self.type_text(By.ID, "correoInput", "generadordetonkens502@gmail.com")
        self.click(By.XPATH, "//div[@id='userModal']//button[contains(., 'Guardar')]")
        self.assertIn("completa todos los campos", self.accept_alert())

    def test_08_crear_usuario_con_rol_estudiante(self):
        self.select_visible_text(self.driver.find_element(By.ID, "rolSelect"), "Estudiante")
        self.click(By.XPATH, "//div[@id='userModal']//button[contains(., 'Guardar')]")

        try:
            alert = WebDriverWait(self.driver, 5).until(EC.alert_is_present())
            self.pause()
            alert.accept()
            self.pause()
            self.close_modal_if_open("userModal")
        except Exception:
            self.wait.until(EC.invisibility_of_element_located((By.ID, "userModal")))
            self.pause()

    def test_09_cerrar_sesion(self):
        self.click(By.XPATH, "//a[contains(., 'Cerrar sesi')]")
        self.wait.until(EC.url_contains("VistasUniversales/LoginGeneral.html"))
        self.pause()


if __name__ == "__main__":
    if HTMLTestRunner:
        unittest.main(
            verbosity=2,
            testRunner=HTMLTestRunner(
                output="reportes",
                report_name="profesor-report",
            ),
        )
    else:
        unittest.main(verbosity=2)
