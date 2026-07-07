from __future__ import annotations

import csv
import json
import random
import time
from abc import ABC, abstractmethod
from datetime import datetime
from functools import wraps
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional, Protocol


# ============================================================
# PROYECTO FINAL POO - SEMANA 15
# SISTEMA DE MONITOREO AMBIENTAL INTELIGENTE
# ============================================================
# Requisitos implementados:
# - Dunder methods: __repr__, __str__, __eq__, __lt__, __add__, __len__, __iter__
# - Decoradores: cachear_medicion, registrar_evento
# - Metaclase: RegistroSensoresMeta
# - Descriptor: RangoValido
# - Patrones de diseño: Observer, Strategy, Factory
# - Sistema funcional con menú, alertas, reportes, JSON, CSV y casos de prueba.
# ============================================================


# ============================================================
# UTILIDADES GENERALES
# ============================================================

def fecha_actual_texto() -> str:
    """Devuelve la fecha actual en formato legible."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def clasificar_riesgo(nivel: float) -> str:
    """Clasifica el nivel de riesgo ambiental de forma simple."""
    if nivel < 25:
        return "BAJO"
    if nivel < 50:
        return "MODERADO"
    if nivel < 75:
        return "ALTO"
    return "CRÍTICO"


def formatear_valor(valor: Any) -> str:
    """Formatea valores numéricos para mostrarlos de forma ordenada en consola."""
    if isinstance(valor, float):
        return f"{valor:.2f}"
    return str(valor)


def imprimir_titulo(titulo: str) -> None:
    """Imprime un título uniforme para las secciones de consola."""
    print("\n" + "=" * 70)
    print(f" {titulo}")
    print("=" * 70)


def imprimir_subtitulo(titulo: str) -> None:
    """Imprime un subtítulo uniforme para separar partes del flujo."""
    print("\n" + "-" * 70)
    print(f" {titulo}")
    print("-" * 70)


def contar_sensores_por_riesgo(sensores: List["Sensor"]) -> Dict[str, int]:
    """Cuenta cuántos sensores existen por cada nivel de riesgo."""
    conteo = {"BAJO": 0, "MODERADO": 0, "ALTO": 0, "CRÍTICO": 0}
    for sensor in sensores:
        conteo[clasificar_riesgo(sensor.nivel_contaminacion)] += 1
    return conteo


# ============================================================
# DECORADORES
# ============================================================

def cachear_medicion(funcion: Callable[..., float]) -> Callable[..., float]:
    """
    Decorador que evita repetir una medición si fue realizada recientemente.

    Uso realista:
    En sensores reales no siempre conviene medir varias veces seguidas porque
    puede consumir energía, generar lecturas repetidas o saturar el sistema.
    """

    @wraps(funcion)
    def envoltura(self: "Sensor", *args: Any, **kwargs: Any) -> float:
        tiempo_actual: float = time.time()

        if self._ultima_medicion is not None:
            diferencia: float = tiempo_actual - self._tiempo_ultima_medicion

            if diferencia < self.segundos_cache:
                print(f"[CACHE] Se reutiliza la última medición de {self.nombre_sensor}.")
                return self._ultima_medicion

        valor: float = funcion(self, *args, **kwargs)
        self._ultima_medicion = valor
        self._tiempo_ultima_medicion = tiempo_actual
        return valor

    return envoltura


def registrar_evento(funcion: Callable[..., Any]) -> Callable[..., Any]:
    """
    Decorador que registra operaciones importantes del sistema.

    Uso realista:
    Sirve como bitácora básica para auditoría del sistema.
    """

    @wraps(funcion)
    def envoltura(*args: Any, **kwargs: Any) -> Any:
        print(f"[LOG {fecha_actual_texto()}] Operación ejecutada: {funcion.__name__}")
        return funcion(*args, **kwargs)

    return envoltura


# ============================================================
# DESCRIPTOR
# ============================================================

class RangoValido:
    """
    Descriptor para validar atributos numéricos dentro de un rango permitido.

    Requisito POO:
    Implementa descriptor mediante __get__ y __set__.
    """

    def __init__(self, minimo: float, maximo: float, nombre: str = "") -> None:
        self.minimo = minimo
        self.maximo = maximo
        self.nombre = nombre
        self.nombre_privado = f"_{nombre}" if nombre else "_valor"

    def __set_name__(self, owner: type, name: str) -> None:
        if not self.nombre:
            self.nombre = name
            self.nombre_privado = f"_{name}"

    def __get__(self, objeto: object, clase: type | None = None) -> float | "RangoValido":
        if objeto is None:
            return self
        return getattr(objeto, self.nombre_privado, 0.0)

    def __set__(self, objeto: object, valor: float) -> None:
        if not isinstance(valor, (int, float)):
            raise TypeError(f"{self.nombre} debe ser un valor numérico.")

        valor_float = float(valor)

        if valor_float < self.minimo or valor_float > self.maximo:
            raise ValueError(
                f"{self.nombre}={valor_float} está fuera del rango permitido "
                f"[{self.minimo}, {self.maximo}]."
            )

        setattr(objeto, self.nombre_privado, valor_float)


# ============================================================
# METACLASE
# ============================================================

class RegistroSensoresMeta(type):
    """
    Metaclase que registra automáticamente las clases de sensores creadas.

    Requisito POO:
    Implementa metaclase mediante __new__.
    """

    sensores_registrados: Dict[str, type] = {}

    def __new__(
        mcls: type,
        nombre: str,
        bases: tuple[type, ...],
        namespace: dict[str, Any]
    ) -> "RegistroSensoresMeta":
        nueva_clase = super().__new__(mcls, nombre, bases, namespace)

        # Solo registramos clases concretas que heredan de Sensor.
        if nombre not in {"Sensor"}:
            RegistroSensoresMeta.sensores_registrados[nombre] = nueva_clase

        return nueva_clase


class ABCRegistroSensoresMeta(RegistroSensoresMeta, type(ABC)):
    """Metaclase combinada para usar ABC y registrar sensores."""
    pass


# ============================================================
# CLASE ABSTRACTA SENSOR
# ============================================================

class Sensor(ABC, metaclass=ABCRegistroSensoresMeta):
    """Clase base abstracta para sensores ambientales."""

    nivel_contaminacion = RangoValido(0.0, 500.0, "nivel_contaminacion")

    def __init__(
        self,
        id_sensor: str,
        nombre_sensor: str,
        ubicacion: str,
        unidad_medida: str
    ) -> None:
        if not id_sensor.strip():
            raise ValueError("El ID del sensor no puede estar vacío.")

        self.id_sensor = id_sensor.strip().upper()
        self.nombre_sensor = nombre_sensor.strip()
        self.ubicacion = ubicacion.strip()
        self.unidad_medida = unidad_medida
        self.estado = "activo"
        self.nivel_contaminacion = 0.0
        self.historial: List[Dict[str, Any]] = []
        self.segundos_cache = 5.0
        self._ultima_medicion: Optional[float] = None
        self._tiempo_ultima_medicion = 0.0

    @property
    def activo(self) -> bool:
        """Indica si el sensor está activo."""
        return self.estado == "activo"

    @activo.setter
    def activo(self, valor: bool) -> None:
        if not isinstance(valor, bool):
            raise TypeError("activo debe ser True o False.")
        self.estado = "activo" if valor else "inactivo"

    @property
    def cantidad_mediciones(self) -> int:
        """Cantidad de registros guardados en el historial del sensor."""
        return len(self.historial)

    @abstractmethod
    def medir(self) -> float:
        """Cada sensor concreto debe implementar su propia medición."""
        raise NotImplementedError

    def activar(self) -> None:
        self.estado = "activo"

    def desactivar(self) -> None:
        self.estado = "inactivo"

    def limpiar_cache(self) -> None:
        self._ultima_medicion = None
        self._tiempo_ultima_medicion = 0.0

    def guardar_en_historial(self, valor: float, detalle: Dict[str, Any]) -> None:
        registro = {
            "fecha": datetime.now().isoformat(timespec="seconds"),
            "id_sensor": self.id_sensor,
            "nombre_sensor": self.nombre_sensor,
            "tipo_sensor": self.__class__.__name__,
            "ubicacion": self.ubicacion,
            "valor_medido": valor,
            "unidad_medida": self.unidad_medida,
            "nivel_contaminacion": self.nivel_contaminacion,
            "riesgo": clasificar_riesgo(self.nivel_contaminacion),
            "detalle": detalle,
        }
        self.historial.append(registro)

    def recomendacion(self) -> str:
        """Recomendación general según el nivel de contaminación."""
        riesgo = clasificar_riesgo(self.nivel_contaminacion)
        if riesgo == "BAJO":
            return "Continuar monitoreo normal."
        if riesgo == "MODERADO":
            return "Revisar tendencia y mantener observación."
        if riesgo == "ALTO":
            return "Realizar inspección preventiva en campo."
        return "Activar protocolo de alerta y comunicar al responsable ambiental."

    # -------------------- DUNDER METHODS --------------------
    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"id_sensor='{self.id_sensor}', "
            f"nombre_sensor='{self.nombre_sensor}', "
            f"ubicacion='{self.ubicacion}', "
            f"estado='{self.estado}', "
            f"nivel_contaminacion={self.nivel_contaminacion})"
        )

    def __str__(self) -> str:
        return (
            f"{self.id_sensor} | {self.nombre_sensor} | {self.ubicacion} | "
            f"Estado: {self.estado} | Riesgo: {clasificar_riesgo(self.nivel_contaminacion)}"
        )

    def __eq__(self, otro: object) -> bool:
        if not isinstance(otro, Sensor):
            return False
        return self.id_sensor == otro.id_sensor

    def __lt__(self, otro: "Sensor") -> bool:
        if not isinstance(otro, Sensor):
            raise TypeError("Solo se pueden comparar sensores.")
        return self.nivel_contaminacion < otro.nivel_contaminacion

    def __add__(self, otro: "Sensor") -> "SensorCombinado":
        if not isinstance(otro, Sensor):
            raise TypeError("Solo se puede combinar un Sensor con otro Sensor.")

        nivel_promedio = round(
            (self.nivel_contaminacion + otro.nivel_contaminacion) / 2,
            2
        )

        return SensorCombinado(
            id_sensor=f"{self.id_sensor}-{otro.id_sensor}",
            nombre_sensor=f"{self.nombre_sensor} + {otro.nombre_sensor}",
            ubicacion=f"{self.ubicacion} / {otro.ubicacion}",
            nivel_contaminacion=nivel_promedio
        )


# ============================================================
# SENSORES CONCRETOS
# ============================================================

class SensorAire(Sensor):
    """Sensor especializado en calidad del aire."""

    co2 = RangoValido(0.0, 5000.0, "co2")
    pm25 = RangoValido(0.0, 500.0, "pm25")
    pm10 = RangoValido(0.0, 600.0, "pm10")

    def __init__(
        self,
        id_sensor: str,
        nombre_sensor: str,
        ubicacion: str,
        co2: float = 420.0,
        pm25: float = 12.0,
        pm10: float = 30.0
    ) -> None:
        super().__init__(id_sensor, nombre_sensor, ubicacion, "ICA Aire")
        self.co2 = co2
        self.pm25 = pm25
        self.pm10 = pm10

    def actualizar_datos(self, co2: float, pm25: float, pm10: float) -> None:
        self.co2 = co2
        self.pm25 = pm25
        self.pm10 = pm10
        self.limpiar_cache()

    @cachear_medicion
    def medir(self) -> float:
        # Fórmula simplificada para un índice de riesgo de aire.
        indice = (self.pm25 * 2.0 + self.pm10 * 1.2 + self.co2 * 0.01) / 3
        self.nivel_contaminacion = round(indice, 2)
        self.guardar_en_historial(
            valor=self.nivel_contaminacion,
            detalle={"co2_ppm": self.co2, "pm25": self.pm25, "pm10": self.pm10}
        )
        return self.nivel_contaminacion

    def evaluar_calidad_aire(self) -> str:
        riesgo = clasificar_riesgo(self.nivel_contaminacion)
        if riesgo == "BAJO":
            return "Buena calidad del aire."
        if riesgo == "MODERADO":
            return "Calidad del aire moderada."
        if riesgo == "ALTO":
            return "Calidad del aire desfavorable para grupos sensibles."
        return "Calidad del aire riesgosa."

    def recomendacion(self) -> str:
        if self.nivel_contaminacion >= 75:
            return "Reducir exposición, revisar fuentes de humo/polvo y notificar a la autoridad ambiental."
        if self.nivel_contaminacion >= 50:
            return "Monitorear partículas y recomendar ventilación controlada."
        return "Condición aceptable; continuar monitoreo."


class SensorAgua(Sensor):
    """Sensor especializado en calidad de agua."""

    ph = RangoValido(0.0, 14.0, "ph")
    turbidez = RangoValido(0.0, 1000.0, "turbidez")
    oxigeno_disuelto = RangoValido(0.0, 20.0, "oxigeno_disuelto")
    conductividad = RangoValido(0.0, 5000.0, "conductividad")

    def __init__(
        self,
        id_sensor: str,
        nombre_sensor: str,
        ubicacion: str,
        ph: float = 7.0,
        turbidez: float = 5.0,
        oxigeno_disuelto: float = 8.0,
        conductividad: float = 500.0
    ) -> None:
        super().__init__(id_sensor, nombre_sensor, ubicacion, "ICA Agua")
        self.ph = ph
        self.turbidez = turbidez
        self.oxigeno_disuelto = oxigeno_disuelto
        self.conductividad = conductividad

    def actualizar_datos(
        self,
        ph: float,
        turbidez: float,
        oxigeno_disuelto: float,
        conductividad: float
    ) -> None:
        self.ph = ph
        self.turbidez = turbidez
        self.oxigeno_disuelto = oxigeno_disuelto
        self.conductividad = conductividad
        self.limpiar_cache()

    @cachear_medicion
    def medir(self) -> float:
        desviacion_ph = abs(self.ph - 7.0) * 10
        penalizacion_oxigeno = max(0.0, 8.0 - self.oxigeno_disuelto) * 8
        penalizacion_conductividad = self.conductividad / 100
        indice = desviacion_ph + self.turbidez + penalizacion_oxigeno + penalizacion_conductividad
        self.nivel_contaminacion = round(indice, 2)
        self.guardar_en_historial(
            valor=self.nivel_contaminacion,
            detalle={
                "ph": self.ph,
                "turbidez_NTU": self.turbidez,
                "oxigeno_disuelto_mgL": self.oxigeno_disuelto,
                "conductividad_uScm": self.conductividad,
            }
        )
        return self.nivel_contaminacion

    def calcular_calidad_agua(self) -> str:
        riesgo = clasificar_riesgo(self.nivel_contaminacion)
        if riesgo == "BAJO":
            return "Agua en condición aceptable."
        if riesgo == "MODERADO":
            return "Agua con señales leves de alteración."
        if riesgo == "ALTO":
            return "Agua con contaminación moderada."
        return "Agua con contaminación alta."

    def detectar_contaminacion(self) -> bool:
        return self.nivel_contaminacion >= 75

    def recomendacion(self) -> str:
        if self.nivel_contaminacion >= 75:
            return "Tomar muestra de laboratorio, restringir uso y comunicar a gestión ambiental."
        if self.nivel_contaminacion >= 50:
            return "Revisar turbidez, pH y posible descarga cercana."
        return "Condición aceptable; continuar monitoreo de río o reservorio."


class SensorTemperatura(Sensor):
    """Sensor especializado en temperatura y humedad ambiental."""

    temperatura = RangoValido(-50.0, 80.0, "temperatura")
    humedad = RangoValido(0.0, 100.0, "humedad")

    def __init__(
        self,
        id_sensor: str,
        nombre_sensor: str,
        ubicacion: str,
        temperatura: float = 24.0,
        humedad: float = 60.0
    ) -> None:
        super().__init__(id_sensor, nombre_sensor, ubicacion, "°C")
        self.temperatura = temperatura
        self.humedad = humedad

    def actualizar_datos(self, temperatura: float, humedad: float) -> None:
        self.temperatura = temperatura
        self.humedad = humedad
        self.limpiar_cache()

    @cachear_medicion
    def medir(self) -> float:
        riesgo_temperatura = abs(self.temperatura - 24.0) * 2
        riesgo_humedad = abs(self.humedad - 60.0) * 0.4
        self.nivel_contaminacion = round(riesgo_temperatura + riesgo_humedad, 2)
        self.guardar_en_historial(
            valor=self.temperatura,
            detalle={"temperatura_c": self.temperatura, "humedad_pct": self.humedad}
        )
        return self.temperatura

    def calcular_sensacion_termica(self) -> float:
        sensacion = self.temperatura + ((self.humedad - 50.0) * 0.05)
        return round(sensacion, 2)

    def evaluar_riesgo_termico(self) -> str:
        if self.temperatura < 10:
            return "Riesgo por temperatura baja."
        if self.temperatura > 35:
            return "Riesgo por temperatura alta."
        return "Temperatura normal."

    def recomendacion(self) -> str:
        if self.temperatura > 35:
            return "Evitar exposición prolongada y activar plan de prevención por calor."
        if self.temperatura < 10:
            return "Revisar condiciones de frío y proteger equipos/personas sensibles."
        return "Temperatura dentro de rango operativo."


class SensorCombinado(Sensor):
    """Sensor creado al combinar dos sensores con el operador +."""

    def __init__(
        self,
        id_sensor: str,
        nombre_sensor: str,
        ubicacion: str,
        nivel_contaminacion: float
    ) -> None:
        super().__init__(id_sensor, nombre_sensor, ubicacion, "Índice combinado")
        self.nivel_contaminacion = nivel_contaminacion

    def medir(self) -> float:
        self.guardar_en_historial(valor=self.nivel_contaminacion, detalle={"tipo": "sensor combinado"})
        return self.nivel_contaminacion


class SensorInteligente(SensorAire, SensorAgua, SensorTemperatura):
    """
    Sensor con herencia múltiple.

    Integra información de varios sensores para estimar el riesgo general.
    """

    def __init__(self, id_sensor: str, nombre_sensor: str, ubicacion: str) -> None:
        Sensor.__init__(
            self,
            id_sensor=id_sensor,
            nombre_sensor=nombre_sensor,
            ubicacion=ubicacion,
            unidad_medida="Índice inteligente"
        )
        self.modo_inteligente = True
        self.umbral_riesgo = 75.0
        self.historial_riesgo: List[float] = []

    @cachear_medicion
    def medir(self) -> float:
        if not self.historial_riesgo:
            self.nivel_contaminacion = 0.0
        else:
            self.nivel_contaminacion = round(sum(self.historial_riesgo) / len(self.historial_riesgo), 2)

        self.guardar_en_historial(
            valor=self.nivel_contaminacion,
            detalle={"modo_inteligente": self.modo_inteligente}
        )
        return self.nivel_contaminacion

    def analizar_riesgo(self, sensores: List[Sensor]) -> str:
        niveles = [sensor.nivel_contaminacion for sensor in sensores if sensor.activo]

        if not niveles:
            return "No hay sensores activos para analizar."

        promedio = round(sum(niveles) / len(niveles), 2)
        self.historial_riesgo.append(promedio)
        self.nivel_contaminacion = promedio
        self.limpiar_cache()

        self.guardar_en_historial(
            valor=promedio,
            detalle={
                "tipo": "análisis integrado",
                "sensores_base": [sensor.id_sensor for sensor in sensores if sensor.activo],
                "descripcion": "Promedio de niveles de contaminación de sensores base"
            }
        )

        if promedio >= self.umbral_riesgo:
            return f"Riesgo ambiental alto. Índice promedio: {promedio}."

        return f"Riesgo ambiental controlado. Índice promedio: {promedio}."

    def detectar_anomalia(self) -> bool:
        return self.nivel_contaminacion >= self.umbral_riesgo

    def predecir_alerta(self) -> bool:
        if len(self.historial_riesgo) < 3:
            return False
        ultimos_tres = self.historial_riesgo[-3:]
        return (sum(ultimos_tres) / len(ultimos_tres)) >= self.umbral_riesgo

    def recomendacion(self) -> str:
        """Recomendación propia para el sensor inteligente.

        Se define explícitamente para evitar que, por herencia múltiple,
        tome la recomendación de SensorAire, SensorAgua o SensorTemperatura.
        """
        if self.nivel_contaminacion >= 75:
            return (
                "Activar protocolo integral de alerta ambiental, revisar sensores críticos "
                "de aire, agua y temperatura, y comunicar al responsable ambiental."
            )
        if self.nivel_contaminacion >= 50:
            return "Realizar inspección preventiva y analizar la tendencia general del ambiente."
        return "Condición general aceptable; continuar monitoreo integral."


# ============================================================
# PATRÓN FACTORY
# ============================================================

class FabricaSensores:
    """
    Patrón Factory.

    Permite crear sensores desde un texto o configuración sin usar directamente
    los constructores concretos en todo el programa.
    """

    @staticmethod
    def crear_sensor(tipo: str, id_sensor: str, nombre: str, ubicacion: str) -> Sensor:
        tipo_normalizado = tipo.strip().lower()

        if tipo_normalizado == "aire":
            return SensorAire(id_sensor, nombre, ubicacion)
        if tipo_normalizado == "agua":
            return SensorAgua(id_sensor, nombre, ubicacion)
        if tipo_normalizado in {"temperatura", "temp"}:
            return SensorTemperatura(id_sensor, nombre, ubicacion)
        if tipo_normalizado in {"inteligente", "ia"}:
            return SensorInteligente(id_sensor, nombre, ubicacion)

        raise ValueError("Tipo de sensor no reconocido. Use: aire, agua, temperatura o inteligente.")


# ============================================================
# PATRÓN STRATEGY
# ============================================================

class EstrategiaMedicion(Protocol):
    """Contrato para estrategias de medición."""

    def ejecutar(self, sensor: Sensor) -> float:
        ...


class MedicionNormal:
    """Estrategia que realiza una medición normal."""

    def ejecutar(self, sensor: Sensor) -> float:
        return sensor.medir()


class MedicionPromedio:
    """Estrategia que realiza tres mediciones y devuelve el promedio."""

    def ejecutar(self, sensor: Sensor) -> float:
        valores: List[float] = []
        for _ in range(3):
            sensor.limpiar_cache()
            valores.append(sensor.medir())
        return round(sum(valores) / len(valores), 2)


class MedicionConReintentos:
    """Estrategia más robusta: intenta medir varias veces si ocurre un error."""

    def __init__(self, intentos: int = 3) -> None:
        self.intentos = intentos

    def ejecutar(self, sensor: Sensor) -> float:
        ultimo_error: Optional[Exception] = None
        for _ in range(self.intentos):
            try:
                sensor.limpiar_cache()
                return sensor.medir()
            except Exception as error:  # En sistema real se registraría en log.
                ultimo_error = error
        raise RuntimeError(f"No se pudo medir el sensor {sensor.id_sensor}: {ultimo_error}")


# ============================================================
# PATRÓN OBSERVER
# ============================================================

class ObservadorAmbiental:
    """Observador que recibe alertas ambientales."""

    def __init__(self, nombre: str, tipo_observador: str, contacto: str = "No registrado") -> None:
        self.nombre = nombre
        self.tipo_observador = tipo_observador
        self.contacto = contacto
        self.activo = True

    def actualizar(self, sensor: Sensor, mensaje: str) -> None:
        if self.activo:
            print(
                f"[ALERTA] {self.nombre} ({self.tipo_observador}) | "
                f"Contacto: {self.contacto} | Sensor: {sensor.nombre_sensor} | {mensaje}"
            )

    def activar(self) -> None:
        self.activo = True

    def desactivar(self) -> None:
        self.activo = False


class AlertaAmbiental:
    """Sujeto del patrón Observer: notifica a sus observadores."""

    def __init__(self) -> None:
        self.observadores: List[ObservadorAmbiental] = []
        self.historial_alertas: List[Dict[str, Any]] = []

    def agregar_observador(self, observador: ObservadorAmbiental) -> None:
        self.observadores.append(observador)

    def eliminar_observador(self, observador: ObservadorAmbiental) -> None:
        if observador in self.observadores:
            self.observadores.remove(observador)

    def generar_alerta(self, sensor: Sensor, mensaje: str) -> None:
        alerta = {
            "fecha": datetime.now().isoformat(timespec="seconds"),
            "sensor": sensor.nombre_sensor,
            "tipo": sensor.__class__.__name__,
            "ubicacion": sensor.ubicacion,
            "nivel_contaminacion": sensor.nivel_contaminacion,
            "riesgo": clasificar_riesgo(sensor.nivel_contaminacion),
            "mensaje": mensaje,
            "recomendacion": sensor.recomendacion(),
        }
        self.historial_alertas.append(alerta)

        for observador in self.observadores:
            observador.actualizar(sensor, mensaje)


# ============================================================
# SISTEMA PRINCIPAL
# ============================================================

class SistemaMonitoreo:
    """Clase controladora principal del sistema."""

    def __init__(self, archivo_json: str = "mediciones.json", archivo_csv: str = "mediciones.csv") -> None:
        self.sensores: List[Sensor] = []
        self.alerta_ambiental = AlertaAmbiental()
        self.estrategia: EstrategiaMedicion = MedicionNormal()
        self.archivo_json = Path(archivo_json)
        self.archivo_csv = Path(archivo_csv)

    # -------------------- DUNDER METHODS DEL SISTEMA --------------------
    def __len__(self) -> int:
        return len(self.sensores)

    def __iter__(self) -> Iterable[Sensor]:
        return iter(self.sensores)

    def __contains__(self, id_sensor: object) -> bool:
        if not isinstance(id_sensor, str):
            return False
        return self.buscar_sensor(id_sensor) is not None

    def agregar_sensor(self, sensor: Sensor) -> None:
        if sensor.id_sensor in self:
            raise ValueError(f"Ya existe un sensor con ID {sensor.id_sensor}.")
        self.sensores.append(sensor)

    def buscar_sensor(self, id_sensor: str) -> Optional[Sensor]:
        id_buscado = id_sensor.strip().upper()
        for sensor in self.sensores:
            if sensor.id_sensor == id_buscado:
                return sensor
        return None

    def cambiar_estrategia(self, estrategia: EstrategiaMedicion) -> None:
        self.estrategia = estrategia

    @registrar_evento
    def medir_todos(self) -> List[Dict[str, Any]]:
        """Mide sensores activos y devuelve resultados estructurados.

        Nota importante:
        El SensorInteligente no mide una variable física directa. Si aún no
        existe un análisis previo, queda como "pendiente" hasta ejecutar el
        análisis inteligente con los sensores base.
        """
        resultados: List[Dict[str, Any]] = []

        for sensor in self.sensores:
            if not sensor.activo:
                continue

            if isinstance(sensor, SensorInteligente) and not sensor.historial_riesgo:
                resultados.append({
                    "id_sensor": sensor.id_sensor,
                    "sensor": sensor.nombre_sensor,
                    "tipo": sensor.__class__.__name__,
                    "ubicacion": sensor.ubicacion,
                    "valor": "Pendiente",
                    "unidad": sensor.unidad_medida,
                    "nivel_contaminacion": sensor.nivel_contaminacion,
                    "riesgo": clasificar_riesgo(sensor.nivel_contaminacion),
                    "recomendacion": "Ejecute el análisis inteligente después de medir los sensores base.",
                    "estado_analisis": "PENDIENTE",
                })
                continue

            valor = self.estrategia.ejecutar(sensor)
            riesgo = clasificar_riesgo(sensor.nivel_contaminacion)
            resultado = {
                "id_sensor": sensor.id_sensor,
                "sensor": sensor.nombre_sensor,
                "tipo": sensor.__class__.__name__,
                "ubicacion": sensor.ubicacion,
                "valor": valor,
                "unidad": sensor.unidad_medida,
                "nivel_contaminacion": sensor.nivel_contaminacion,
                "riesgo": riesgo,
                "recomendacion": sensor.recomendacion(),
                "estado_analisis": "MEDIDO",
            }
            resultados.append(resultado)

            if sensor.nivel_contaminacion >= 75:
                self.alerta_ambiental.generar_alerta(
                    sensor,
                    "Nivel crítico detectado. Se requiere revisión ambiental."
                )

        return resultados

    def generar_reporte(self) -> None:
        """Muestra un reporte ordenado de sensores registrados."""
        imprimir_titulo("REPORTE DE SENSORES REGISTRADOS")

        if not self.sensores:
            print("No hay sensores registrados.")
            return

        print(
            f"{'ID':<7} {'TIPO':<22} {'NOMBRE':<35} "
            f"{'UBICACIÓN':<25} {'ESTADO':<10} {'RIESGO':<10}"
        )
        print("-" * 115)

        for sensor in self.sensores:
            print(
                f"{sensor.id_sensor:<7} "
                f"{sensor.__class__.__name__:<22} "
                f"{sensor.nombre_sensor:<35} "
                f"{sensor.ubicacion:<25} "
                f"{sensor.estado:<10} "
                f"{clasificar_riesgo(sensor.nivel_contaminacion):<10}"
            )

        print("\nInterpretación: los sensores inician con riesgo BAJO porque aún no necesariamente se han procesado mediciones.")

    def dashboard(self) -> None:
        """Muestra un dashboard resumido e interpretado del estado ambiental."""
        imprimir_titulo("DASHBOARD AMBIENTAL")
        print(f"Fecha de consulta: {fecha_actual_texto()}")
        print(f"Sensores registrados: {len(self)}")
        print(f"Alertas generadas: {len(self.alerta_ambiental.historial_alertas)}")

        if not self.sensores:
            print("No hay sensores registrados.")
            return

        total_mediciones = sum(sensor.cantidad_mediciones for sensor in self.sensores)

        if total_mediciones == 0:
            print("\nEstado del sistema: SIN MEDICIONES PROCESADAS")
            print("Los sensores están registrados, pero todavía no se han procesado lecturas ambientales.")
            print("Siguiente paso recomendado: use la opción 3 para cargar un escenario y luego la opción 4 para medir.")

            print("\nDetalle por sensor:")
            print(f"{'ID':<7} {'SENSOR':<35} {'TIPO':<22} {'ESTADO':<10} {'MEDICIONES':<12} {'RIESGO':<10}")
            print("-" * 105)
            for sensor in self.sensores:
                print(
                    f"{sensor.id_sensor:<7} {sensor.nombre_sensor:<35} {sensor.__class__.__name__:<22} "
                    f"{sensor.estado:<10} {sensor.cantidad_mediciones:<12} {clasificar_riesgo(sensor.nivel_contaminacion):<10}"
                )
            return

        sensores_ordenados = sorted(self.sensores, key=lambda s: s.nivel_contaminacion, reverse=True)
        mayor_riesgo = sensores_ordenados[0]
        promedio = round(sum(sensor.nivel_contaminacion for sensor in self.sensores) / len(self.sensores), 2)
        conteo = contar_sensores_por_riesgo(self.sensores)

        print(f"\nPromedio de riesgo ambiental: {promedio} ({clasificar_riesgo(promedio)})")
        print(f"Sensor con mayor riesgo: {mayor_riesgo.nombre_sensor} - {mayor_riesgo.nivel_contaminacion}")
        print(
            "Distribución de riesgos: "
            f"BAJO={conteo['BAJO']} | MODERADO={conteo['MODERADO']} | "
            f"ALTO={conteo['ALTO']} | CRÍTICO={conteo['CRÍTICO']}"
        )

        print("\nDetalle por sensor:")
        print(f"{'ID':<7} {'SENSOR':<35} {'TIPO':<22} {'NIVEL':<12} {'RIESGO':<10} {'MEDICIONES':<12}")
        print("-" * 105)
        for sensor in sensores_ordenados:
            print(
                f"{sensor.id_sensor:<7} {sensor.nombre_sensor:<35} {sensor.__class__.__name__:<22} "
                f"{sensor.nivel_contaminacion:<12} {clasificar_riesgo(sensor.nivel_contaminacion):<10} {sensor.cantidad_mediciones:<12}"
            )

        print("\nInterpretación del dashboard:")
        riesgo_promedio = clasificar_riesgo(promedio)
        if riesgo_promedio == "CRÍTICO":
            print("Estado general: CRÍTICO")
            print("Interpretación: el sistema detecta una condición ambiental peligrosa.")
            print("Acción recomendada: activar protocolo ambiental, revisar sensores críticos y comunicar al responsable.")
        elif riesgo_promedio == "ALTO":
            print("Estado general: ALTO")
            print("Interpretación: existen señales importantes de riesgo ambiental.")
            print("Acción recomendada: realizar inspección preventiva y mantener monitoreo intensivo.")
        elif riesgo_promedio == "MODERADO":
            print("Estado general: MODERADO")
            print("Interpretación: el ambiente presenta alteraciones controladas.")
            print("Acción recomendada: continuar monitoreo y revisar tendencia.")
        else:
            print("Estado general: BAJO")
            print("Interpretación: no se detectan condiciones ambientales críticas en este momento.")
            print("Acción recomendada: continuar monitoreo normal.")

    def mostrar_alertas(self) -> None:
        """Muestra el historial de alertas ambientales."""
        imprimir_titulo("HISTORIAL DE ALERTAS")
        if not self.alerta_ambiental.historial_alertas:
            print("No existen alertas registradas.")
            print("Siguiente paso recomendado: cargue un escenario crítico con la opción 3 y mida con la opción 4.")
            return

        print(f"Total de alertas registradas: {len(self.alerta_ambiental.historial_alertas)}\n")
        for indice, alerta in enumerate(self.alerta_ambiental.historial_alertas, start=1):
            print(f"Alerta N.° {indice}")
            print(f"Fecha: {alerta['fecha']}")
            print(f"Sensor: {alerta['sensor']} ({alerta['tipo']})")
            print(f"Ubicación: {alerta['ubicacion']}")
            print(f"Nivel: {alerta['nivel_contaminacion']} | Riesgo: {alerta['riesgo']}")
            print(f"Mensaje: {alerta['mensaje']}")
            print(f"Recomendación: {alerta['recomendacion']}")
            print("-" * 70)

    @registrar_evento
    def guardar_datos_json(self) -> None:
        datos = {
            "fecha_guardado": datetime.now().isoformat(timespec="seconds"),
            "descripcion": "Exportación del sistema de monitoreo ambiental inteligente",
            "sensores": [],
            "alertas": self.alerta_ambiental.historial_alertas,
        }

        for sensor in self.sensores:
            datos["sensores"].append({
                "id_sensor": sensor.id_sensor,
                "nombre_sensor": sensor.nombre_sensor,
                "tipo": sensor.__class__.__name__,
                "ubicacion": sensor.ubicacion,
                "estado": sensor.estado,
                "unidad_medida": sensor.unidad_medida,
                "nivel_contaminacion": sensor.nivel_contaminacion,
                "riesgo": clasificar_riesgo(sensor.nivel_contaminacion),
                "cantidad_mediciones": sensor.cantidad_mediciones,
                "historial": sensor.historial,
            })

        with open(self.archivo_json, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, ensure_ascii=False, indent=4)

        print(f"Archivo JSON generado correctamente: {self.archivo_json}")
        print("Contenido guardado: sensores, niveles de riesgo, historial de mediciones y alertas.")

    @registrar_evento
    def exportar_csv(self) -> None:
        campos = [
            "fecha", "id_sensor", "nombre_sensor", "tipo_sensor", "ubicacion",
            "valor_medido", "unidad_medida", "nivel_contaminacion", "riesgo", "detalle"
        ]

        registros: List[Dict[str, Any]] = []
        for sensor in self.sensores:
            for registro in sensor.historial:
                registro_csv = registro.copy()
                registro_csv["detalle"] = json.dumps(registro_csv.get("detalle", {}), ensure_ascii=False)
                registros.append(registro_csv)

        with open(self.archivo_csv, "w", encoding="utf-8", newline="") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=campos)
            escritor.writeheader()
            escritor.writerows(registros)

        print(f"Archivo CSV generado correctamente: {self.archivo_csv}")
        print(f"Cantidad de registros exportados: {len(registros)}")
        print("Uso recomendado: análisis posterior en Excel, Python, Power BI o herramientas estadísticas.")

    def mostrar_clases_registradas(self) -> None:
        """Muestra las clases registradas automáticamente por la metaclase."""
        imprimir_titulo("CLASES REGISTRADAS POR METACLASE")

        descripciones = {
            "SensorAire": "Sensor especializado en calidad del aire.",
            "SensorAgua": "Sensor especializado en calidad de agua.",
            "SensorTemperatura": "Sensor especializado en temperatura y humedad ambiental.",
            "SensorCombinado": "Sensor generado al combinar dos sensores con el operador +.",
            "SensorInteligente": "Sensor que integra los niveles de riesgo de varios sensores.",
        }

        total = len(RegistroSensoresMeta.sensores_registrados)
        print(f"Total de clases registradas: {total}\n")

        for indice, nombre_clase in enumerate(RegistroSensoresMeta.sensores_registrados, start=1):
            descripcion = descripciones.get(nombre_clase, "Clase registrada automáticamente.")
            print(f"{indice}. {nombre_clase:<22} -> {descripcion}")

        print("\nInterpretación:")
        print("La metaclase registra automáticamente las clases concretas de sensores creadas en el sistema.")
        print("Esto demuestra programación orientada a objetos avanzada y evita registros manuales repetitivos.")


# ============================================================
# FUNCIONES AUXILIARES DEL MENÚ
# ============================================================

def leer_float(mensaje: str) -> float:
    """Lee un número decimal desde consola y valida el formato."""
    while True:
        try:
            return float(input(mensaje))
        except ValueError:
            print("Ingrese un número válido. Ejemplo: 36.5")


def crear_sistema_inicial() -> SistemaMonitoreo:
    """Crea el sistema inicial con sensores y observadores por defecto."""
    sistema = SistemaMonitoreo()

    sistema.alerta_ambiental.agregar_observador(
        ObservadorAmbiental(
            nombre="Centro de Control Ambiental",
            tipo_observador="Institución",
            contacto="control.ambiental@municipalidad.gob.pe"
        )
    )

    sistema.alerta_ambiental.agregar_observador(
        ObservadorAmbiental(
            nombre="Responsable de Campo",
            tipo_observador="Técnico",
            contacto="987654321"
        )
    )

    sistema.agregar_sensor(SensorAire("A001", "Sensor de Aire Urbano", "Zona urbana central"))
    sistema.agregar_sensor(SensorAgua("W001", "Sensor de Agua de Río", "Ribera principal"))
    sistema.agregar_sensor(SensorTemperatura("T001", "Sensor de Temperatura Ambiental", "Zona forestal"))
    sistema.agregar_sensor(SensorInteligente("IA001", "Sensor Inteligente Ambiental", "Estación integral"))

    return sistema


def mostrar_resultados_medicion(resultados: List[Dict[str, Any]]) -> None:
    """Muestra los resultados de medición en formato profesional."""
    imprimir_titulo("RESULTADOS DE MEDICIÓN")

    if not resultados:
        print("No hay resultados para mostrar.")
        return

    print(
        f"{'ID':<7} {'SENSOR':<35} {'TIPO':<20} "
        f"{'VALOR':<12} {'UNIDAD':<18} {'NIVEL':<12} {'RIESGO':<10} {'ESTADO':<10}"
    )
    print("-" * 130)

    for resultado in resultados:
        print(
            f"{resultado.get('id_sensor', '-'):<7} "
            f"{resultado['sensor']:<35} "
            f"{resultado['tipo']:<20} "
            f"{formatear_valor(resultado['valor']):<12} "
            f"{resultado['unidad']:<18} "
            f"{formatear_valor(resultado['nivel_contaminacion']):<12} "
            f"{resultado['riesgo']:<10} "
            f"{resultado.get('estado_analisis', 'MEDIDO'):<10}"
        )

    sensores_criticos = [resultado for resultado in resultados if resultado["riesgo"] == "CRÍTICO"]
    medidos = [resultado for resultado in resultados if resultado.get("estado_analisis") != "PENDIENTE"]

    print("\nResumen de la medición:")
    print(f"Sensores mostrados: {len(resultados)}")
    print(f"Sensores medidos directamente: {len(medidos)}")
    print(f"Sensores en riesgo crítico: {len(sensores_criticos)}")

    if medidos:
        mayor_riesgo = max(medidos, key=lambda resultado: resultado["nivel_contaminacion"])
        print(f"Sensor con mayor riesgo medido: {mayor_riesgo['sensor']} ({mayor_riesgo['nivel_contaminacion']})")

    if sensores_criticos:
        print("Estado general: ALERTA AMBIENTAL")
        print("Acción recomendada: revisar sensores críticos y comunicar al responsable ambiental.")
    else:
        print("Estado general: MONITOREO NORMAL")
        print("Acción recomendada: continuar seguimiento periódico.")

    print("\nSiguiente paso recomendado: use la opción 10 para analizar el riesgo con SensorInteligente.")


def mostrar_mensaje_estrategia(nombre: str, descripcion: str, uso: str) -> None:
    """Muestra un mensaje uniforme cuando se cambia la estrategia de medición."""
    imprimir_titulo("ESTRATEGIA DE MEDICIÓN ACTUALIZADA")
    print(f"Estrategia activa: {nombre}")
    print(f"Descripción: {descripcion}")
    print(f"Uso recomendado: {uso}")
    print("Siguiente paso recomendado: use la opción 4 para medir todos los sensores.")


def registrar_datos_reales(sistema: SistemaMonitoreo) -> None:
    """Permite ingresar manualmente lecturas ambientales."""
    imprimir_titulo("REGISTRO MANUAL DE LECTURAS AMBIENTALES")
    print("Esta opción permite ingresar datos como si fueran lecturas tomadas en campo.")
    print("Después de registrar los datos, use la opción 4 para procesar la medición.\n")

    sistema.generar_reporte()

    print("\nIDs disponibles:")
    print("- A001  -> Sensor de Aire Urbano")
    print("- W001  -> Sensor de Agua de Río")
    print("- T001  -> Sensor de Temperatura Ambiental")
    print("- IA001 -> Sensor Inteligente Ambiental")
    print("\nNota: el SensorInteligente no se actualiza manualmente; analiza a los demás sensores.")

    id_sensor = input("\nIngrese el ID del sensor a actualizar: ").strip().upper()
    sensor = sistema.buscar_sensor(id_sensor)

    if sensor is None:
        print("No se encontró el sensor. Verifique el ID ingresado.")
        return

    try:
        if isinstance(sensor, SensorInteligente):
            print("\nEl SensorInteligente no recibe datos manuales.")
            print("Primero actualice o mida sensores de aire, agua o temperatura.")
            print("Luego use la opción 10 para analizar el riesgo general.")
            return

        if isinstance(sensor, SensorAire):
            imprimir_subtitulo("DATOS DEL SENSOR DE AIRE")
            print("Ejemplo realista: CO2=1300, PM2.5=95, PM10=160")
            co2 = leer_float("CO2 (ppm): ")
            pm25 = leer_float("PM2.5: ")
            pm10 = leer_float("PM10: ")
            sensor.actualizar_datos(co2, pm25, pm10)
            print("\nDatos del sensor de aire actualizados correctamente.")

        elif isinstance(sensor, SensorAgua):
            imprimir_subtitulo("DATOS DEL SENSOR DE AGUA")
            print("Ejemplo realista: pH=5.8, turbidez=95, oxígeno=3, conductividad=1800")
            ph = leer_float("pH: ")
            turbidez = leer_float("Turbidez (NTU): ")
            oxigeno = leer_float("Oxígeno disuelto (mg/L): ")
            conductividad = leer_float("Conductividad (µS/cm): ")
            sensor.actualizar_datos(ph, turbidez, oxigeno, conductividad)
            print("\nDatos del sensor de agua actualizados correctamente.")

        elif isinstance(sensor, SensorTemperatura):
            imprimir_subtitulo("DATOS DEL SENSOR DE TEMPERATURA")
            print("Ejemplo realista: temperatura=36, humedad=82")
            temperatura = leer_float("Temperatura °C: ")
            humedad = leer_float("Humedad %: ")
            sensor.actualizar_datos(temperatura, humedad)
            print("\nDatos del sensor de temperatura actualizados correctamente.")

        print("\nLectura registrada. Para procesarla, use la opción 4: Medir todos los sensores.")

    except (ValueError, TypeError) as error:
        print(f"\nError de validación: {error}")
        print("El dato ingresado está fuera del rango permitido para este sensor.")


def simular_escenario_realista(sistema: SistemaMonitoreo) -> None:
    """Carga un escenario ambiental crítico y muestra los datos asignados."""
    aire = sistema.buscar_sensor("A001")
    agua = sistema.buscar_sensor("W001")
    temperatura = sistema.buscar_sensor("T001")

    imprimir_titulo("ESCENARIO AMBIENTAL REALISTA CARGADO")
    print("Se simula una situación crítica con contaminación en río, aire alterado y temperatura alta.\n")

    if isinstance(aire, SensorAire):
        aire.actualizar_datos(co2=1300, pm25=95, pm10=160)
        print("Sensor de Aire Urbano:")
        print("- CO2: 1300 ppm")
        print("- PM2.5: 95")
        print("- PM10: 160\n")

    if isinstance(agua, SensorAgua):
        agua.actualizar_datos(ph=5.8, turbidez=95, oxigeno_disuelto=3.0, conductividad=1800)
        print("Sensor de Agua de Río:")
        print("- pH: 5.8")
        print("- Turbidez: 95 NTU")
        print("- Oxígeno disuelto: 3.0 mg/L")
        print("- Conductividad: 1800 µS/cm\n")

    if isinstance(temperatura, SensorTemperatura):
        temperatura.actualizar_datos(temperatura=36, humedad=82)
        print("Sensor de Temperatura Ambiental:")
        print("- Temperatura: 36 °C")
        print("- Humedad: 82 %\n")

    print("Escenario preparado correctamente.")
    print("Siguiente paso recomendado: use la opción 4 para medir todos los sensores.")


def crear_sensor_desde_menu(sistema: SistemaMonitoreo) -> None:
    """Crea un nuevo sensor usando el patrón Factory."""
    imprimir_titulo("CREAR SENSOR MEDIANTE PATRÓN FACTORY")
    print("Tipos disponibles: aire, agua, temperatura, inteligente")
    print("\nEjemplo de uso:")
    print("Tipo de sensor: aire")
    print("ID del sensor: A002")
    print("Nombre: Sensor de Aire Secundario")
    print("Ubicación: Zona industrial\n")

    tipo = input("Tipo de sensor: ").strip()
    id_sensor = input("ID del sensor: ").strip().upper()
    nombre = input("Nombre del sensor: ").strip()
    ubicacion = input("Ubicación: ").strip()

    try:
        sensor = FabricaSensores.crear_sensor(tipo, id_sensor, nombre, ubicacion)
        sistema.agregar_sensor(sensor)
        print("\nSensor creado correctamente mediante Factory.")
        print(f"Resultado: {sensor}")
        print("Interpretación: el sistema creó el objeto sin llamar directamente al constructor concreto.")
    except ValueError as error:
        print(f"Error: {error}")


def probar_dunder(sistema: SistemaMonitoreo) -> None:
    """Demuestra el uso de métodos especiales o dunder methods."""
    if len(sistema.sensores) < 2:
        print("Se requieren al menos dos sensores para demostrar los métodos especiales.")
        return

    sensor_1 = sistema.sensores[0]
    sensor_2 = sistema.sensores[1]
    combinado = sensor_1 + sensor_2

    imprimir_titulo("DEMOSTRACIÓN DE MÉTODOS ESPECIALES DE POO")

    print("\n1. __repr__ -> Representación técnica del objeto")
    print("Uso: sirve para depuración o revisión interna.")
    print("Resultado:")
    print(repr(sensor_1))

    print("\n2. __str__ -> Representación amigable del objeto")
    print("Uso: sirve para mostrar información entendible al usuario.")
    print("Resultado:")
    print(str(sensor_1))

    print("\n3. __add__ -> Combinación de sensores")
    print("Uso: permite combinar dos sensores usando el operador +.")
    print("Resultado:")
    print(f"Sensor combinado: {combinado.id_sensor}")
    print(f"Nombre: {combinado.nombre_sensor}")
    print(f"Nivel promedio de contaminación: {combinado.nivel_contaminacion}")
    print(f"Riesgo combinado: {clasificar_riesgo(combinado.nivel_contaminacion)}")

    print("\n4. __lt__ -> Comparación por nivel de contaminación")
    print("Uso: permite comparar si un sensor tiene menor riesgo que otro.")
    print("Resultado:")
    print(f"{sensor_1.nombre_sensor} < {sensor_2.nombre_sensor}: {sensor_1 < sensor_2}")

    print("\n5. __eq__ -> Comparación por ID del sensor")
    print("Uso: permite verificar si dos sensores representan el mismo dispositivo.")
    print("Resultado:")
    print(f"{sensor_1.id_sensor} == {sensor_2.id_sensor}: {sensor_1 == sensor_2}")

    print("\n6. __len__ -> Cantidad de sensores en el sistema")
    print("Uso: permite usar len(sistema).")
    print("Resultado:")
    print(f"Cantidad de sensores registrados: {len(sistema)}")

    print("\n7. __contains__ -> Búsqueda de sensores en el sistema")
    print("Uso: permite usar 'A001' in sistema.")
    print("Resultado:")
    print(f"¿Existe A001 en el sistema?: {'A001' in sistema}")

    print("\nConclusión:")
    print("Los métodos especiales permiten que los objetos del sistema se comporten de forma más natural en Python.")


def analizar_sensor_inteligente(sistema: SistemaMonitoreo) -> None:
    """Analiza el riesgo ambiental general usando el SensorInteligente."""
    sensor_inteligente = None
    for sensor in sistema.sensores:
        if isinstance(sensor, SensorInteligente):
            sensor_inteligente = sensor
            break

    if sensor_inteligente is None:
        print("No existe SensorInteligente registrado.")
        return

    sensores_base = [sensor for sensor in sistema.sensores if not isinstance(sensor, SensorInteligente)]
    total_mediciones = sum(sensor.cantidad_mediciones for sensor in sensores_base)

    imprimir_titulo("ANÁLISIS CON SENSOR INTELIGENTE")

    if total_mediciones == 0:
        print("No existen mediciones previas para analizar.")
        print("El SensorInteligente necesita primero los resultados de aire, agua y temperatura.")
        print("Siguiente paso recomendado: use la opción 3 y luego la opción 4.")
        return

    print("El sistema integrará los niveles de contaminación de los sensores base.\n")
    print(f"{'ID':<7} {'SENSOR BASE':<35} {'NIVEL':<12} {'RIESGO':<10}")
    print("-" * 70)

    for sensor in sensores_base:
        print(
            f"{sensor.id_sensor:<7} {sensor.nombre_sensor:<35} "
            f"{sensor.nivel_contaminacion:<12} {clasificar_riesgo(sensor.nivel_contaminacion):<10}"
        )

    resultado = sensor_inteligente.analizar_riesgo(sensores_base)

    print("\nResultado del análisis inteligente:")
    print(resultado)
    print(f"Nivel general calculado: {sensor_inteligente.nivel_contaminacion}")
    print(f"Riesgo general: {clasificar_riesgo(sensor_inteligente.nivel_contaminacion)}")

    if sensor_inteligente.detectar_anomalia():
        sistema.alerta_ambiental.generar_alerta(
            sensor_inteligente,
            "El SensorInteligente detectó una anomalía ambiental general."
        )
        print("Acción recomendada: activar protocolo integral de revisión ambiental.")
    else:
        print("Acción recomendada: continuar monitoreo preventivo.")

    if sensor_inteligente.predecir_alerta():
        print("Predicción: si la tendencia continúa, se mantendrá una condición de alerta.")


def generar_datos_aleatorios(sistema: SistemaMonitoreo) -> None:
    """Genera datos ambientales simulados para aire, agua y temperatura."""
    aire = sistema.buscar_sensor("A001")
    agua = sistema.buscar_sensor("W001")
    temperatura = sistema.buscar_sensor("T001")

    if isinstance(aire, SensorAire):
        co2 = round(random.uniform(420, 1800), 2)
        pm25 = round(random.uniform(8, 125), 2)
        pm10 = round(random.uniform(25, 220), 2)
        aire.actualizar_datos(co2=co2, pm25=pm25, pm10=pm10)
        print(f"Datos aire generados -> CO2: {co2} ppm | PM2.5: {pm25} | PM10: {pm10}")

    if isinstance(agua, SensorAgua):
        ph = round(random.uniform(5.5, 8.6), 2)
        turbidez = round(random.uniform(3, 130), 2)
        oxigeno = round(random.uniform(2.0, 9.0), 2)
        conductividad = round(random.uniform(300, 2300), 2)
        agua.actualizar_datos(ph=ph, turbidez=turbidez, oxigeno_disuelto=oxigeno, conductividad=conductividad)
        print(
            f"Datos agua generados -> pH: {ph} | Turbidez: {turbidez} NTU | "
            f"Oxígeno: {oxigeno} mg/L | Conductividad: {conductividad} µS/cm"
        )

    if isinstance(temperatura, SensorTemperatura):
        temp = round(random.uniform(18, 39), 2)
        humedad = round(random.uniform(45, 92), 2)
        temperatura.actualizar_datos(temperatura=temp, humedad=humedad)
        print(f"Datos temperatura generados -> Temperatura: {temp} °C | Humedad: {humedad}%")


def simular_tiempo_real(sistema: SistemaMonitoreo, repeticiones: int = 5, intervalo: int = 2) -> None:
    """Simula monitoreo ambiental en tiempo real."""
    imprimir_titulo("MONITOREO AMBIENTAL EN TIEMPO REAL")
    print("Generando datos simulados como si vinieran de sensores físicos.")
    print(f"Cantidad de lecturas: {repeticiones}")
    print(f"Intervalo entre lecturas: {intervalo} segundos")

    for numero_lectura in range(1, repeticiones + 1):
        imprimir_subtitulo(f"LECTURA EN TIEMPO REAL N.° {numero_lectura}")
        generar_datos_aleatorios(sistema)

        print("\nProcesando mediciones...")
        resultados = sistema.medir_todos()
        mostrar_resultados_medicion(resultados)

        print("\nAnálisis del SensorInteligente:")
        analizar_sensor_inteligente(sistema)

        print("\nResumen parcial del dashboard:")
        sistema.dashboard()

        if numero_lectura < repeticiones:
            print(f"\nEsperando {intervalo} segundos para la siguiente lectura...")
            time.sleep(intervalo)

    print("\nSimulación en tiempo real finalizada correctamente.")


def mostrar_resumen_ejecutivo(sistema: SistemaMonitoreo) -> None:
    """Muestra un cierre ejecutivo para la demostración."""
    imprimir_titulo("RESUMEN EJECUTIVO FINAL")

    if not sistema.sensores:
        print("No hay sensores registrados.")
        return

    promedio = round(sum(sensor.nivel_contaminacion for sensor in sistema.sensores) / len(sistema.sensores), 2)
    mayor = max(sistema.sensores, key=lambda sensor: sensor.nivel_contaminacion)
    conteo = contar_sensores_por_riesgo(sistema.sensores)

    print(f"Estado general del sistema: {clasificar_riesgo(promedio)}")
    print(f"Promedio de riesgo ambiental: {promedio}")
    print(f"Sensor con mayor riesgo: {mayor.nombre_sensor} ({mayor.nivel_contaminacion})")
    print(f"Sensores críticos detectados: {conteo['CRÍTICO']}")
    print(f"Alertas generadas: {len(sistema.alerta_ambiental.historial_alertas)}")
    print(f"Archivos generados: {sistema.archivo_json} y {sistema.archivo_csv}")

    if clasificar_riesgo(promedio) in {"ALTO", "CRÍTICO"}:
        print("Acción recomendada: activar protocolo ambiental e inspeccionar la zona afectada.")
    else:
        print("Acción recomendada: mantener monitoreo preventivo.")


def demo_automatica_exposicion(sistema: SistemaMonitoreo) -> None:
    """Ejecuta una demostración integral del sistema para exposición."""
    imprimir_titulo("DEMOSTRACIÓN INTEGRAL DEL SISTEMA")

    print("\n1. Sensores registrados en el sistema:")
    sistema.generar_reporte()

    print("\n2. Clases registradas automáticamente por la metaclase:")
    sistema.mostrar_clases_registradas()

    print("\n3. Cargando escenario ambiental realista...")
    simular_escenario_realista(sistema)

    print("\n4. Midiendo sensores base con polimorfismo...")
    sistema.cambiar_estrategia(MedicionNormal())
    resultados = sistema.medir_todos()
    mostrar_resultados_medicion(resultados)

    print("\n5. Analizando riesgo general con SensorInteligente...")
    analizar_sensor_inteligente(sistema)

    print("\n6. Demostrando métodos especiales de POO:")
    probar_dunder(sistema)

    print("\n7. Mostrando dashboard ambiental:")
    sistema.dashboard()

    print("\n8. Mostrando historial de alertas:")
    sistema.mostrar_alertas()

    print("\n9. Guardando datos en JSON:")
    sistema.guardar_datos_json()

    print("\n10. Exportando mediciones en CSV:")
    sistema.exportar_csv()

    print("\n11. Cierre ejecutivo del sistema:")
    mostrar_resumen_ejecutivo(sistema)

    imprimir_titulo("DEMOSTRACIÓN FINALIZADA CORRECTAMENTE")

def ejecutar_casos_prueba(sistema: SistemaMonitoreo) -> None:
    print("\n===== CASOS DE PRUEBA AUTOMÁTICOS =====")

    print("Caso 1: Medición normal con datos iniciales.")
    sistema.cambiar_estrategia(MedicionNormal())
    sistema.medir_todos()
    print("OK: el sistema midió sensores activos.")

    print("\nCaso 2: Validación con descriptor.")
    try:
        sensor_agua = sistema.buscar_sensor("W001")
        if isinstance(sensor_agua, SensorAgua):
            sensor_agua.actualizar_datos(ph=20, turbidez=5, oxigeno_disuelto=8, conductividad=500)
    except ValueError as error:
        print(f"OK: descriptor bloqueó dato inválido: {error}")

    print("\nCaso 3: Escenario crítico y alertas.")
    simular_escenario_realista(sistema)
    sistema.medir_todos()
    analizar_sensor_inteligente(sistema)
    print("OK: se generaron alertas si los niveles fueron críticos.")

    print("\nCaso 4: Strategy con medición promedio.")
    sistema.cambiar_estrategia(MedicionPromedio())
    sistema.medir_todos()
    print("OK: se aplicó Strategy MedicionPromedio.")

    print("\nCaso 5: Dunder methods.")
    probar_dunder(sistema)
    print("OK: métodos dunder ejecutados.")


# ============================================================
# MENÚ PRINCIPAL
# ============================================================

def mostrar_menu() -> None:
    print("\n================================================")
    print(" SISTEMA DE MONITOREO AMBIENTAL INTELIGENTE")
    print("================================================")
    print("1. Listar sensores")
    print("2. Registrar datos ambientales reales")
    print("3. Simular escenario realista")
    print("4. Medir todos los sensores")
    print("5. Dashboard ambiental")
    print("6. Cambiar a medición normal")
    print("7. Cambiar a medición promedio")
    print("8. Cambiar a medición con reintentos")
    print("9. Demostrar métodos especiales de POO")
    print("10. Analizar riesgo con SensorInteligente")
    print("11. Demostrar metaclase y registro de sensores")
    print("12. Mostrar historial de alertas")
    print("13. Guardar datos en JSON")
    print("14. Exportar mediciones en CSV")
    print("15. Crear sensor mediante patrón Factory")
    print("16. Ejecutar casos de prueba automáticos")
    print("17. Monitoreo ambiental en tiempo real")
    print("18. Demostración integral del sistema")
    print("0. Salir")


def ejecutar_cli() -> None:
    sistema = crear_sistema_inicial()

    while True:
        mostrar_menu()
        opcion = input("Seleccione una opción: ").strip()

        if opcion == "1":
            sistema.generar_reporte()
        elif opcion == "2":
            registrar_datos_reales(sistema)
        elif opcion == "3":
            simular_escenario_realista(sistema)
        elif opcion == "4":
            resultados = sistema.medir_todos()
            mostrar_resultados_medicion(resultados)
        elif opcion == "5":
            sistema.dashboard()
        elif opcion == "6":
            sistema.cambiar_estrategia(MedicionNormal())
            mostrar_mensaje_estrategia(
                nombre="Medición normal",
                descripcion="cada sensor realizará una sola lectura directa.",
                uso="cuando se necesita una medición rápida del estado ambiental."
            )
        elif opcion == "7":
            sistema.cambiar_estrategia(MedicionPromedio())
            mostrar_mensaje_estrategia(
                nombre="Medición promedio",
                descripcion="cada sensor realizará 3 mediciones y se calculará el promedio.",
                uso="reducir errores o variaciones en sensores reales."
            )
        elif opcion == "8":
            sistema.cambiar_estrategia(MedicionConReintentos())
            mostrar_mensaje_estrategia(
                nombre="Medición con reintentos",
                descripcion="si ocurre un error, el sistema intentará medir nuevamente.",
                uso="mejorar la tolerancia a fallos en sensores físicos."
            )
        elif opcion == "9":
            probar_dunder(sistema)
        elif opcion == "10":
            analizar_sensor_inteligente(sistema)
        elif opcion == "11":
            sistema.mostrar_clases_registradas()
        elif opcion == "12":
            sistema.mostrar_alertas()
        elif opcion == "13":
            sistema.guardar_datos_json()
        elif opcion == "14":
            sistema.exportar_csv()
        elif opcion == "15":
            crear_sensor_desde_menu(sistema)
        elif opcion == "16":
            ejecutar_casos_prueba(sistema)
        elif opcion == "17":
            simular_tiempo_real(sistema, repeticiones=5, intervalo=2)
        elif opcion == "18":
            demo_automatica_exposicion(sistema)
        elif opcion == "0":
            print("Saliendo del sistema...")
            break
        else:
            print("Opción no válida. Intente nuevamente.")


if __name__ == "__main__":
    ejecutar_cli()




    

