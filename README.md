# Dashboard: retiro de empleados (IBM HR Analytics)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://retiro-empleados-monica.streamlit.app)

## Descripción

Este proyecto es la Tarea 4 del curso Programación para el análisis de datos de la UNAD. Toma el análisis exploratorio (EDA) que hice en la Tarea 3 y lo presenta en un dashboard interactivo hecho con Streamlit, pensado para personas que no trabajan con datos, como un jefe de talento humano o un gerente.

El dataset es IBM HR Analytics Employee Attrition & Performance: 1.470 empleados de una empresa ficticia creada por IBM y 35 variables (edad, departamento, cargo, nivel del cargo, ingreso mensual, horas extra, años en la empresa y si el empleado se retiró). No tiene valores faltantes. Lo escogí porque la rotación de personal es un problema que cualquier empresa entiende y porque permite comparar a quienes se van con quienes se quedan.

El dashboard no hace un análisis nuevo. Usa los mismos datos, gráficos y la misma prueba estadística de la Tarea 3, pero con filtros para que el usuario explore por su cuenta y con una explicación en lenguaje sencillo.

## Dashboard publicado

https://retiro-empleados-monica.streamlit.app

![Captura del dashboard](captura_dashboard.png)

## Hallazgos principales

- El 16,1 % de los empleados se retiró (237 de 1.470).
- Quienes se retiraron ganaban en promedio 4.787 USD al mes y quienes siguen 6.833 USD. La prueba t de Welch confirma que la diferencia no es casualidad (t = -7,48; p = 4,4e-13).
- Entre los 18 y 29 años se retira el 27,9 %, casi el doble del promedio.
- Entre quienes hacen horas extra se retira el 30,5 %; entre quienes no, el 10,4 %.
- El ingreso sube de forma muy pareja con el nivel del cargo (correlación de 0,95). Es una relación, no una causa.

## Estructura del repositorio

| Archivo | Contenido |
|---|---|
| `app.py` | Código del dashboard |
| `empleados_ibm_hr.csv` | Dataset (1.470 filas, 35 columnas) |
| `requirements.txt` | Librerías necesarias |
| `captura_dashboard.png` | Captura del dashboard publicado |

## Cómo ejecutarlo en su computador

1. Instale Python 3.10 o superior.
2. Clone el repositorio:
   ```
   git clone https://github.com/monicabautista-unad/dashboard-retiro-empleados-ibm.git
   cd dashboard-retiro-empleados-ibm
   ```
3. Instale las librerías:
   ```
   pip install -r requirements.txt
   ```
4. Ejecute la aplicación:
   ```
   streamlit run app.py
   ```
5. Abra http://localhost:8501 en el navegador.

## Autora

Mónica Johanna Bautista Hurtado  
Programación para el análisis de datos (203008069), grupo 47  
Universidad Nacional Abierta y a Distancia (UNAD)  
Diciembre de 2026
