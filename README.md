# 🤖 SOS Asientos Bot

<p align="center">
  <img src="https://img.shields.io/badge/Automatizaci%C3%B3n-SOS%20Contador-blue" alt="Automatización SOS Contador">
  <img src="https://img.shields.io/badge/Python-FastAPI-green" alt="Python FastAPI">
</p>

¡Bienvenido! Este proyecto automatiza la carga de asientos contables en la plataforma **[SOS Contador](https://www.sos-contador.com)**. 

La carga manual de asientos complejos (como aquellos con más de 20 líneas) requiere mucho tiempo y esfuerzo. Esta solución te permite importar estos asientos desde un archivo Excel, validarlos y cargarlos automáticamente usando un bot.

---

## ✨ Características Principales

* ⏱️ **Ahorro de Tiempo:** Elimina la carga manual línea por línea.
* ⚖️ **Validación Contable Automática:** Verifica instantáneamente que el asiento cierre (la suma del *Debe* sea igual a la del *Haber*).
* ✅ **Control de Cuentas:** Asegura que las cuentas contables ingresadas en el Excel pertenezcan efectivamente al plan de cuentas del cliente.
* 🤖 **Carga Automatizada:** Utiliza un navegador automatizado para inyectar los datos directo en el sistema web.

---

## ⚙️ ¿Cómo funciona?

![frontend_sos-bot](otros_files/Frontend-carga.png)

El proceso consta de los siguientes pasos:

1. **📄 Preparación de Archivos:** 
   Se requieren dos archivos Excel:
   * **Archivo de Asientos:** Con el formato de plantilla predeterminado, detallando fechas, descripciones y valores.
   
   * **Plan de Cuentas:** Descargado previamente de SOS Contador (debe convertirse de `.xls` a `.xlsx`).
2. **🛡️ Validación:** 
   El bot cruza la información para asegurar que no haya errores antes de la carga (asientos desbalanceados o cuentas inexistentes).
3. **🚀 Ejecución del Bot:** 
   * Se abre una ventana de navegador automatizada.
   * El usuario inicia sesión manualmente con sus credenciales.
   * El usuario navega a **Contabilidad -> Asientos Manuales y Cierres**.
   * Desde el panel de control del bot, se dispara la carga automática donde podrás ver el progreso.

![progreso de la carga](otros_files/Frontend-carga-2.png)
---

## 💻 Stack Tecnológico

* **Backend:** Python, FastAPI, Uvicorn
* **Frontend:** HTML, Bootstrap 5, Jinja2
* **Automatización / Bot:** Selenium WebDriver
* **Procesamiento de Datos:** Manejo de Excel con Python

---

## 🛠️ Instalación y Configuración Local

Si deseas correr este proyecto en tu propia computadora, sigue estos pasos:

### 1. Instalar Python (Si no lo tienes)

1. Ve a la página oficial: [python.org/downloads](https://www.python.org/downloads/)

2. Descarga la última versión para Windows.
3. **¡MUY IMPORTANTE!** Al ejecutar el instalador, asegúrate de marcar la casilla en la parte inferior que dice **"Add Python to PATH"** (o "Agregar python.exe al PATH"). Esto permitirá que tu computadora reconozca los comandos de Python desde la terminal.
4. Completa la instalación haciendo clic en "Install Now".

### 2. Preparar el Proyecto

1. Descarga o clona los archivos de este proyecto en una carpeta de tu computadora.
2. Abre una terminal (Símbolo del sistema o PowerShell) y navega hasta la carpeta del proyecto.

### 3. Crear el Entorno Virtual e Instalar Dependencias

Para mantener todo organizado, crearemos un entorno virtual que instale únicamente lo necesario para este bot:
```bash
# Crear entorno virtual (solo la primera vez)
python -m venv .venv

# Activar el entorno virtual (Windows)
.venv\Scripts\activate

# Instalar las librerías necesarias
pip install -r requirements.txt
```
*(Nota: Si usas Mac/Linux, el comando de activación es `source .venv/bin/activate`)*

### 4. Ejecutar la Aplicación
Con el entorno activado y las dependencias instaladas, inicia el servidor:
```bash
# Iniciar el servidor web (asegúrate de estar en la carpeta raíz del proyecto)
python -m uvicorn app.main:app --reload
```
Finalmente, abre tu navegador web de preferencia y entra a: `http://127.0.0.1:8000`

---

## 🚀 Guía de Uso

1. Inicia la aplicación local siguiendo los pasos de instalación y abre `http://127.0.0.1:8000`.
2. Desde el Dashboard web, carga el **Archivo de Asientos** (Excel) y el **Archivo de Cuentas Contables**.
3. Revisa los resultados de la validación. Si hay errores, corrígelos en el Excel y vuelve a subir el archivo.
4. Si la validación es exitosa, presiona **"Abrir Navegador"**.
5. Inicia sesión en SOS Contador y ve a la pantalla de **Asientos Manuales y Cierres**.
6. Presiona **"Iniciar Carga"** y el bot comenzará a tipear todos los asientos por ti. ✨

![SOS Asientos BOT](otros_files/asientos-contables-example.png)

---
## 🗃️ Formato de los archivos

1. Archivo de asientos: Tiene un formato específico que deberás respetar. Desde la pantalla principal (hipervínculo `Plantilla`) podes descargar un ejemplo vacío. Para completarlo, seguir los siguientes pasos:
   * id: Cada asiento deberá tener un identificador único
   * desCAsiento: Es el nombre con el que se registrará el asiento
   * nroCuenta: Es el identificador único de cada rubro, dato que se obtiene de SOS Contador.
   * desCuenta[Opcional]: Es la descripción del número de cuenta.
   * debe: Valor numérico a registrar en el debe para el rubro seleccionado.
   * haber: Valor numérico a registrar en el haber para el rubro seleccionado.

![asiento-modelo](otros_files/asiento-modelo.png)

2. Archivo de cuentas contables: Hay que descargarlo de SOS y guardarlo en formato `xlsx` ya que el archivo original viene en formato `xls`.

![cuentas-contables-modelo](otros_files/cuentas-contables-modelo.png)

## 📹 Videos

## Carga de archivos y validación

[![Carga de archivos y validación](https://img.youtube.com/vi/f8WfEQStwaQ/0.jpg)](https://www.youtube.com/watch?v=f8WfEQStwaQ)


## SOS Asientos Bot en acción

[![SOS Asientos Bot en acción](https://img.youtube.com/vi/Q3IxqkvI4xQ/0.jpg)](https://www.youtube.com/watch?v=Q3IxqkvI4xQ)

---

*Desarrollado para potenciar la productividad y simplificar la vida del contador.* 📊
