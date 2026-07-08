# Sistema de Monitoreo Ambiental Inteligente

## Descripción del proyecto

Este proyecto presenta un **Sistema de Monitoreo Ambiental Inteligente** desarrollado en **Python**. El sistema simula el registro, medición, análisis y almacenamiento de datos ambientales mediante sensores especializados de aire, agua, temperatura y un sensor inteligente integrador.

El programa permite evaluar niveles de contaminación, clasificar el riesgo ambiental, generar alertas automáticas y exportar la información en formatos **JSON** y **CSV** para su posterior análisis.

---

## Objetivo general

Aplicar los principales conceptos de la **Programación Orientada a Objetos (POO)** en un caso práctico relacionado con el monitoreo ambiental, integrando sensores, validaciones, reportes, alertas y almacenamiento de datos.

---

## Objetivos específicos

- Implementar clases y objetos para representar sensores ambientales.
- Aplicar encapsulamiento mediante propiedades y validaciones.
- Utilizar herencia simple y herencia múltiple en la estructura del sistema.
- Demostrar polimorfismo mediante el método de medición de sensores.
- Implementar métodos especiales o métodos *dunder*.
- Aplicar decoradores, descriptores y metaclases.
- Incorporar patrones de diseño como Observer, Strategy y Factory.
- Guardar resultados en archivos JSON y CSV.
- Mostrar reportes, alertas y un dashboard ambiental desde consola.

---

## Tecnologías utilizadas

- **Lenguaje:** Python 3
- **Editor recomendado:** Visual Studio Code
- **Formatos de almacenamiento:** JSON y CSV
- **Tipo de aplicación:** Aplicación de consola

---

## Estructura del proyecto

```text
sistema-monitoreo-ambiental/
│
├── main.py             # Archivo principal del sistema
├── mediciones.json     # Archivo de salida con sensores, mediciones y alertas
├── mediciones.csv      # Archivo de salida en formato tabular
└── README.md           # Documentación del proyecto
```

---

## Archivo principal

El archivo principal del proyecto es:

```text
main.py
```

Desde este archivo se ejecuta el menú principal del sistema y se accede a las funciones de registro, medición, análisis, alertas, exportación y demostración del proyecto.

---

## Funcionalidades principales

El sistema permite:

1. Listar sensores registrados.
2. Registrar datos ambientales reales.
3. Simular un escenario ambiental realista.
4. Medir todos los sensores activos.
5. Mostrar un dashboard ambiental.
6. Generar alertas por riesgo crítico.
7. Analizar el riesgo general con un sensor inteligente.
8. Probar métodos especiales de POO.
9. Mostrar clases registradas automáticamente por metaclase.
10. Guardar información en un archivo JSON.
11. Exportar mediciones a un archivo CSV.
12. Ejecutar casos de prueba automáticos.
13. Realizar una demostración integral del sistema.

---

## Sensores implementados

| Sensor | Descripción |
|---|---|
| `SensorAire` | Evalúa la calidad del aire usando CO2, PM2.5 y PM10. |
| `SensorAgua` | Evalúa la calidad del agua usando pH, turbidez, oxígeno disuelto y conductividad. |
| `SensorTemperatura` | Evalúa condiciones ambientales mediante temperatura y humedad. |
| `SensorInteligente` | Integra los niveles de contaminación de los sensores base y calcula un riesgo general. |
| `SensorCombinado` | Se genera al combinar sensores mediante el operador `+`. |

---

## Conceptos de Programación Orientada a Objetos aplicados

### 1. Clases y objetos

El sistema utiliza clases para representar sensores, alertas, observadores, estrategias de medición y el sistema principal.

### 2. Encapsulamiento

Se emplean propiedades y validaciones para controlar el acceso y modificación de los atributos internos de los sensores.

### 3. Herencia simple

Los sensores especializados heredan de una clase base abstracta llamada `Sensor`.

### 4. Herencia múltiple

La clase `SensorInteligente` integra comportamientos asociados a sensores de aire, agua y temperatura.

### 5. Polimorfismo

Cada sensor implementa su propia versión del método `medir()`, permitiendo que el sistema procese diferentes sensores de manera uniforme.

### 6. Métodos dunder

Se implementan métodos especiales para mejorar el comportamiento de los objetos en Python.

Métodos utilizados:

```text
__repr__
__str__
__eq__
__lt__
__add__
__len__
__iter__
__contains__
```

### 7. Decoradores

Se utilizan decoradores para registrar eventos y optimizar mediciones repetidas mediante caché.

### 8. Descriptor

Se implementa un descriptor para validar rangos numéricos permitidos en los sensores.

### 9. Metaclase

Se utiliza una metaclase para registrar automáticamente las clases de sensores creadas en el sistema.

---

## Patrones de diseño implementados

| Patrón | Aplicación en el sistema |
|---|---|
| Observer | Notifica automáticamente a los responsables cuando se genera una alerta ambiental. |
| Strategy | Permite cambiar la estrategia de medición sin modificar la clase principal. |
| Factory | Permite crear sensores de forma ordenada y flexible a partir de un tipo definido. |

---

## Almacenamiento de datos

El sistema genera dos archivos principales:

### `mediciones.json`

Guarda la información completa del sistema, incluyendo:

- Sensores registrados.
- Historial de mediciones.
- Niveles de contaminación.
- Clasificación de riesgo.
- Alertas generadas.

### `mediciones.csv`

Guarda las mediciones en formato tabular. Este archivo puede abrirse en herramientas como:

- Microsoft Excel
- Google Sheets
- Power BI
- Python
- Google Colab

---

## Clasificación del riesgo ambiental

El sistema clasifica el nivel de contaminación en cuatro categorías:

| Nivel de contaminación | Riesgo |
|---:|---|
| Menor a 25 | Bajo |
| 25 a 49.99 | Moderado |
| 50 a 74.99 | Alto |
| 75 o más | Crítico |

---

## Cómo ejecutar el proyecto

### Paso 1: Abrir la carpeta del proyecto

Abrir la carpeta del proyecto en **Visual Studio Code**.

### Paso 2: Abrir la terminal

Desde Visual Studio Code, abrir una terminal nueva.

### Paso 3: Ejecutar el programa

Ejecutar el siguiente comando:

```bash
python main.py
```

En algunos equipos puede ser necesario usar:

```bash
python3 main.py
```

---

## Orden recomendado para probar el sistema

Para una demostración ordenada, se recomienda ejecutar las opciones en este orden:

```text
1. Listar sensores
3. Simular escenario realista
4. Medir todos los sensores
5. Dashboard ambiental
9. Probar métodos dunder
10. Analizar riesgo con SensorInteligente
11. Mostrar clases registradas por metaclase
12. Mostrar historial de alertas
13. Guardar datos en JSON
14. Exportar mediciones en CSV
16. Ejecutar casos de prueba automáticos
18. Demostración integral del sistema
```

Este orden permite mostrar primero la estructura del sistema, luego el procesamiento de datos, después los conceptos avanzados de POO y finalmente la exportación de resultados.

---

## Ejemplo de funcionamiento general

1. El sistema inicia con sensores ambientales registrados.
2. El usuario puede cargar un escenario ambiental realista.
3. Los sensores calculan su nivel de contaminación.
4. El sistema clasifica el riesgo ambiental.
5. Si el riesgo es crítico, se generan alertas automáticas.
6. El sensor inteligente analiza el riesgo general.
7. El dashboard muestra el resumen ambiental.
8. Los resultados se guardan en archivos JSON y CSV.

---

## Resultados esperados

Al ejecutar el proyecto, el sistema puede mostrar información como:

- Sensores registrados.
- Niveles de contaminación por sensor.
- Clasificación del riesgo ambiental.
- Alertas generadas.
- Sensor con mayor riesgo.
- Promedio de riesgo ambiental.
- Reporte general del sistema.
- Exportación de datos a JSON y CSV.

---

## Uso académico del proyecto

Este proyecto demuestra la aplicación de la Programación Orientada a Objetos en un caso práctico. Además, permite relacionar conceptos de software con un problema ambiental realista, como la supervisión de aire, agua y temperatura en zonas urbanas, rurales o naturales.

---

## Posibles mejoras futuras

- Implementar una interfaz gráfica.
- Conectar sensores físicos reales mediante Arduino o ESP32.
- Guardar datos en una base de datos como SQLite.
- Crear gráficos estadísticos de las mediciones.
- Desarrollar una versión web del sistema.
- Integrar modelos predictivos para anticipar riesgos ambientales.

---

## Autor

**Jheison Wesley Ramos Becerra**  
**Edgar Heiner Jauregui Epiquien**
Estudiante de Programación Orientada a Objetos

---

## Nota final

Para ejecutar correctamente el proyecto se recomienda tener instalado **Python 3** y conservar los archivos principales en la misma carpeta del proyecto.
