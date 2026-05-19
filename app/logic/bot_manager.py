import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import threading
import traceback

class RemoteBrowser:
    def __init__(self):
        options = webdriver.ChromeOptions()
        self.driver = webdriver.Chrome(options=options)
        self.Key = Keys

    def go_to(self, url):
        self.driver.get(url)

    def execute_script(self, script):
        self.driver.execute_script(script)

    def click(self, text=None, tag=None, classname=None, number=1):
        try:
            if tag and classname:
                selector = f"{tag}.{classname.replace(' ', '.')}"
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                desc = selector
            elif text:
                # Try to find by text or value
                xpath = f"""
                //*[contains(text(), '{text}')]
                | //input[@value='{text}']
                | //input[@placeholder='{text}']
                | //button[contains(text(), '{text}')]
                """
                elements = self.driver.find_elements(By.XPATH, xpath)
                desc = text
            else:
                return

            if len(elements) >= number:
                elements[number-1].click()
            else:
                raise Exception(f"No se encontró el elemento '{desc}' (número {number})")
        except Exception as e:
            print(f"Error en click: {e}. XPATH = {xpath}")
            raise

    def type(self, text, into=None, clear=False, tag=None, classname=None):
        try:
            element = None
            if tag and classname:
                selector = f"{tag}.{classname.replace(' ', '.')}"
                WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
                element = self.driver.find_element(By.CSS_SELECTOR, selector)
                desc = selector
            elif into:
                # Try finding by placeholder, value, or text
                xpath = f"//input[@placeholder='{into}'] | //input[contains(@value, '{into}')] | //textarea[@placeholder='{into}']"
                WebDriverWait(self.driver, 5).until(EC.presence_of_element_located((By.XPATH, xpath)))
                element = self.driver.find_element(By.XPATH, xpath)
                desc = into
            else:
                element = self.driver.switch_to.active_element
                desc = "elemento activo"

            if element:
                # Scroll into view
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", element)
                time.sleep(0.5)
                element.click() # Ensure focus
                if clear:
                    # More aggressive clear for masked inputs
                    element.send_keys(Keys.CONTROL + "a")
                    element.send_keys(Keys.BACKSPACE)
                    time.sleep(0.2)
                
                if text:
                    element.send_keys(text)
                    time.sleep(0.2)
            else:
                raise Exception(f"No se pudo determinar el elemento '{desc}' para escribir")
        except Exception as e:
            print(f"Error en type: {e}")
            raise Exception(f"Fallo al escribir en '{desc}': {str(e)}")

    def find_elements(self, text=None, tag=None, classname=None, number=1):
            try:
                if tag and classname:
                    selector = f"{tag}.{classname.replace(' ', '.')}"
                    elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                    desc = selector
                elif text:
                    # Try to find by text or value
                    xpath = f"""
                    //*[contains(text(), '{text}')]
                    | //input[@value='{text}']
                    | //input[@placeholder='{text}']
                    | //button[contains(text(), '{text}')]
                    """
                    elements = self.driver.find_elements(By.XPATH, xpath)
                    desc = text
                else:
                    return
                
                if len(elements) >= number:
                    return elements
                else:
                    raise Exception(f"No se encontró el elemento '{desc}' (número {number})")
            except Exception as e:
                print(f"Error en click: {e}. XPATH = {xpath}")
                raise
    
    def press(self, key):
        self.driver.switch_to.active_element.send_keys(key)

    def scrolly(self, amount):
        self.driver.execute_script(f"window.scrollBy(0, {amount});")
    
    def refresh(self):
        self.driver.refresh()
        time.sleep(2)   

class BotManager:
    def __init__(self):
        self.web = None
        self.is_running = False
        self.progress = 0
        self.total = 0
        self.current_action = ""
        self.stop_requested = False
        self.logs = []

    def start_browser(self):
        if self.web is None:
            self.add_log("Abriendo navegador Chrome local...")
            self.web = RemoteBrowser()
            self.web.go_to('https://soft.sos-contador.com/web/default.asp')
            self.add_log("Navegador abierto. Por favor, inicie sesión manualmente.")
        return True

    def add_log(self, message):
        self.logs.append(f"{time.strftime('%H:%M:%S')} - {message}")
        self.current_action = message

    def run_import(self, consolidado):
        self.is_running = True
        self.stop_requested = False
        self.total = len(consolidado)
        self.progress = 0
        self.logs = []
        
        thread = threading.Thread(target=self._process_asientos, args=(consolidado,))
        thread.start()

    def _process_asientos(self, consolidado):
        try:
            for i, asiento in enumerate(consolidado):
                if self.stop_requested:
                    self.add_log("Proceso detenido por el usuario.")
                    break
                
                self.add_log(f"Cargando asiento {i+1}/{self.total}: {asiento['descAsiento'][0]}")
                self._cargar_asiento(asiento)
                self.progress = i + 1
                
            if not self.stop_requested:
                self.add_log("¡Carga completada con éxito!")
        except Exception as e:
            #tb_str = ''.join(traceback.format_tb(e.__traceback__))
            self.add_log(f"Error durante la carga: {str(e)}")
        finally:
            self.is_running = False

    def _cargar_asiento(self, asiento):
        web = self.web
        if not web:
            raise Exception("El navegador no está abierto.")

        counter = 0
        validation = False

        while(not validation):
            
            if counter == 3:
                raise Exception("No se pudo cargar el asiento. Error en SOS Contador.")
            
            fechaAsiento = asiento['fecha'][0]
            if hasattr(fechaAsiento, 'strftime'):
                fechaAsiento = fechaAsiento.strftime("%d/%m/%Y")
            
            descAsiento = asiento['descAsiento'][0]
            numCuenta = asiento['numCuenta']
            debe = asiento['debe']
            haber = asiento['haber']
            cantidad = len(numCuenta)
            ultimo = cantidad - 1

            time.sleep(1)
            
            # Deshabilitar eventos focus que pueden molestar
            web.execute_script("""
                var form = document.querySelector("#tabla-rapida > tbody > tr > td > div > div.form-container > form");
                if(window.$ && form) $(form).off("focusin");
            """)
            
            # 1. Fecha del asiento
            web.click(tag="input", classname="c_fecha")
            web.type("", into="  /  /    ", clear=True, tag="input", classname="c_fecha")
            web.type(fechaAsiento, into="  /  /    ", clear=True, tag="input", classname="c_fecha")
            
            # 2. Hacer click en el IVA
            web.click("Fecha IVA",tag="input", classname="form-control c_subdiario")
            
            # 3. Leyenda
            web.type(descAsiento, tag="textarea", classname="c_observaciones")
            time.sleep(1)

            # 4. Selecciono la cuenta    
            web.click("Seleccione cuenta contable")
            time.sleep(1)
            
            for i in range(cantidad):
                
                # 5. Cargar cuenta
                web.type(numCuenta[i])
                time.sleep(1)
                web.press(web.Key.DOWN)
                web.press(web.Key.ENTER)
                time.sleep(1)    

                # 6. Cargar debe
                web.type(str(debe[i]))
                web.press(web.Key.TAB)
                time.sleep(1)  
                
                # 7. Cargar haber
                web.type(str(haber[i]))
                web.press(web.Key.TAB)
                time.sleep(1)
                
                # 8. Nuevo renglón
                
                if i != ultimo:
                    web.driver.execute_script("""
                        document.querySelector('button.btn.btn-primary.btn-xs').click();
                    """) 
            
            web.driver.execute_script("""
            document.querySelector("#tabla-rapida > tbody > tr > td > div > div.form-container > form > div.panel-body.panel-movfondos > div.row.xs-mov-footer > div.xs-mov-subtot > label").click();
            """)

            # 4. Validar que el asiento se haya cargado correctamente
            element_debe = web.find_elements(tag='input', classname="form-control c_total_debe")
            total_debe = float(element_debe[0].get_attribute('value'))
            element_haber = web.find_elements(tag='input', classname="form-control c_total_haber")
            total_haber = float(element_haber[0].get_attribute('value'))

            if total_debe == total_haber:
                validation = True                
                time.sleep(1)
                # Guardar
                web.click("Guardar", tag="button", classname="btn btn-success btn-sm grabardatos")
                time.sleep(1)
                #Aceptar
                web.driver.execute_script("""
                    document.querySelector('body > div.bootbox.modal.fade.bootbox-confirm.in > div > div > div.modal-footer > button.btn.btn-primary').click();
                """)
            else:
                counter += 1
                web.refresh()
            
            # Esperar 3 segundos a que la página se cargue
            time.sleep(3)        
            
            

bot_manager = BotManager()
