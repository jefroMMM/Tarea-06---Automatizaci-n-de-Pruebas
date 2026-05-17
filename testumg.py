import os
import shutil
import tempfile
import time
import unittest
from pyunitreport import HTMLTestRunner
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By


def remove_old_chromedriver_from_path():
    path_parts = os.environ.get('PATH', '').split(os.pathsep)
    os.environ['PATH'] = os.pathsep.join(
        part for part in path_parts
        if os.path.normcase(os.path.normpath(part)) != os.path.normcase(r'C:\Python')
    )


class HelloWorld(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        remove_old_chromedriver_from_path()
        options = Options()
        cls.profile_dir = tempfile.mkdtemp()
        options.add_argument(f'--user-data-dir={cls.profile_dir}')
        options.add_argument('--remote-debugging-port=0')
        options.add_argument('--disable-gpu')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        cls.driver = webdriver.Chrome(options=options)
        driver = cls.driver
        driver.implicitly_wait(30)

    def test_visit_demopage(self):
        driver = self.driver
        driver.get('https://seleniumbase.io/demo_page')

        text_input = driver.find_element(By.XPATH, '//*[@id="myTextInput"]')
        text_input.clear()
        text_input.send_keys('umg')

        text_area_cell = driver.find_element(By.XPATH, '//*[@id="tbodyId"]/tr[2]/td[4]')
        text_area = text_area_cell.find_element(By.TAG_NAME, 'textarea')
        text_area.clear()
        text_area.send_keys('pura perdida')

        slider = driver.find_element(By.XPATH, '//*[@id="mySlider"]')
        slider_width = slider.size['width']
        target_offset = int((slider_width * 0.8) - (slider_width / 2))
        ActionChains(driver).move_to_element_with_offset(slider, target_offset, 0).click().perform()

        time.sleep(5)

    @classmethod
    def tearDownClass(cls):
        cls.driver.quit()
        shutil.rmtree(cls.profile_dir, ignore_errors=True)

if __name__ == "__main__":
    unittest.main(verbosity = 2, testRunner = HTMLTestRunner(output = 'reportes', report_name = 'hello-world-report'))
