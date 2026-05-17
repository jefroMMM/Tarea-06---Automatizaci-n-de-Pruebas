import json
import os
import shutil
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from datetime import date, timedelta
from urllib.parse import urljoin

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

try:
    from pyunitreport import HTMLTestRunner
except ImportError:
    HTMLTestRunner = None


PROJECT_BASE_URL = os.environ.get("PROJECT_BASE_URL", "http://127.0.0.1:5500/")
API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:3000/")
STUDENT_EMAIL = os.environ.get("STUDENT_EMAIL", "Estudiante@prueba.com")
STUDENT_PASSWORD = os.environ.get("STUDENT_PASSWORD", "Estudiante")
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


def api_json(path):
    with urllib.request.urlopen(urljoin(API_BASE_URL, path), timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def api_put_json(path, payload):
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        urljoin(API_BASE_URL, path),
        data=data,
        headers={"Content-Type": "application/json"},
        method="PUT",
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def asegurar_espacio_activo():
    espacios = api_json("api/espacios")
    candidatos = [
        espacio
        for espacio in espacios
        if espacio.get("tipo") in ("Salon", "Salón", "SalÃ³n", "Laboratorio")
    ]

    if not candidatos:
        raise AssertionError("No hay salones o laboratorios registrados para ejecutar el flujo.")

    espacio = next((item for item in candidatos if item.get("estado") == "Activo"), candidatos[0])

    if espacio.get("estado") != "Activo":
        api_put_json(f"api/espacios/{espacio['id_espacio']}", {"estado": "Activo"})

    return espacio


class FlujoEstudiante(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        wait_for_url(urljoin(API_BASE_URL, "api/test"))
        wait_for_url(PROJECT_BASE_URL)
        asegurar_espacio_activo()

        options = Options()
        cls.profile_dir = tempfile.mkdtemp()
        options.add_argument(f"--user-data-dir={cls.profile_dir}")
        options.add_argument("--remote-debugging-port=0")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1366,900")
        options.add_argument("--disable-features=PasswordLeakDetection")
        options.add_experimental_option(
            "prefs",
            {
                "credentials_enable_service": False,
                "profile.password_manager_enabled": False,
                "profile.password_manager_leak_detection": False,
            },
        )

        cls.driver = webdriver.Chrome(options=options)
        cls.driver.implicitly_wait(5)
        cls.wait = WebDriverWait(cls.driver, 25)
        cls.reservation_date = (date.today() + timedelta(days=30 + int(time.time()) % 300)).isoformat()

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

    def accept_alert(self):
        alert = self.wait.until(EC.alert_is_present())
        text = alert.text
        self.pause()
        alert.accept()
        self.pause()
        return text

    def set_date_filter(self, reservation_date):
        self.driver.execute_script(
            """
            const input = document.getElementById('filtroFecha');
            input.value = arguments[0];
            input.dispatchEvent(new Event('change', { bubbles: true }));
            """,
            reservation_date,
        )
        self.wait.until(lambda d: "Cargando espacios" not in d.find_element(By.ID, "espacios-grid").text)
        self.pause()

    def open_first_active_space_modal(self):
        self.wait.until(EC.visibility_of_element_located((By.ID, "espacios-grid")))
        reservar = self.wait.until(
            EC.element_to_be_clickable((By.XPATH, "//section[@id='espacios-grid']//button[normalize-space()='Reservar']"))
        )
        reservar.click()
        self.pause()
        self.wait.until(EC.visibility_of_element_located((By.ID, "reservaModal")))
        self.pause()

    def set_reservation_hours(self, start, end):
        self.type_text(By.ID, "reservaHoraInicio", start)
        self.type_text(By.ID, "reservaHoraFin", end)
        self.driver.execute_script("validarDisponibilidadSeleccionada();")
        self.pause()

    def create_reservation_from_modal(self):
        boton = self.wait.until(EC.presence_of_element_located((By.ID, "reservaSubmitBtn")))
        self.wait.until(lambda d: not boton.get_attribute("disabled"))
        self.driver.execute_script("arguments[0].scrollIntoView({ block: 'center' });", boton)
        self.pause()
        try:
            boton.click()
        except Exception:
            self.driver.execute_script("arguments[0].click();", boton)
        self.pause()
        self.assertIn("Reserva creada", self.accept_alert())
        self.wait.until(lambda d: "hidden" in d.find_element(By.ID, "reservaModal").get_attribute("class"))
        self.pause()

    def go_to_my_reservations(self):
        self.click(By.XPATH, "//span[normalize-space()='Mis Reservas']")
        self.wait.until(EC.visibility_of_element_located((By.ID, "mis-reservas-tbody")))
        self.pause()

    def delete_first_reservation_for_date(self, reservation_date):
        row = self.wait.until(
            EC.visibility_of_element_located(
                (
                    By.XPATH,
                    f"//tbody[@id='mis-reservas-tbody']/tr[td[contains(normalize-space(), '{reservation_date}')]]",
                )
            )
        )
        row.find_element(By.XPATH, ".//button[contains(., 'Eliminar')]").click()
        self.pause()
        self.assertIn("cancelar", self.accept_alert().lower())
        self.wait.until(EC.staleness_of(row))
        self.pause()

    def test_01_login_estudiante_correcto(self):
        self.open_page("VistasUniversales/LoginGeneral.html")
        self.type_text(By.ID, "email", STUDENT_EMAIL)
        self.type_text(By.ID, "password", STUDENT_PASSWORD)
        self.click(By.CSS_SELECTOR, "#loginForm button[type='submit']")

        self.wait.until(EC.url_contains("VistasEstudiante/ReservaEstudiantes.html"))
        self.wait.until(EC.visibility_of_element_located((By.ID, "espacios-grid")))
        self.wait.until(lambda d: "Cargando espacios" not in d.find_element(By.ID, "espacios-grid").text)
        self.pause()

    def test_02_filtrar_fecha_y_abrir_reserva(self):
        self.set_date_filter(self.reservation_date)
        self.open_first_active_space_modal()

    def test_03_validar_horario_incorrecto(self):
        self.set_reservation_hours("12:00", "11:00")
        self.assertIn("hora de inicio debe ser menor", self.driver.find_element(By.ID, "reservaValidacion").text)

    def test_04_crear_reserva_11_a_12(self):
        self.set_reservation_hours("11:00", "12:00")
        self.create_reservation_from_modal()

    def test_05_validar_conflicto_horario_ocupado(self):
        self.open_first_active_space_modal()
        self.set_reservation_hours("11:00", "12:00")
        self.assertIn("ya esta asignado", self.driver.find_element(By.ID, "reservaValidacion").text.lower())

    def test_06_corregir_y_crear_reserva_14_a_15(self):
        self.set_reservation_hours("14:00", "15:00")
        self.create_reservation_from_modal()

    def test_07_ir_a_mis_reservas(self):
        self.go_to_my_reservations()

    def test_08_eliminar_reserva_creada(self):
        self.delete_first_reservation_for_date(self.reservation_date)


if __name__ == "__main__":
    if HTMLTestRunner:
        unittest.main(
            verbosity=2,
            testRunner=HTMLTestRunner(
                output="reportes",
                report_name="estudiante-report",
            ),
        )
    else:
        unittest.main(verbosity=2)
