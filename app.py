# Dashboard de la Tarea 4: retiro de empleados (IBM HR Analytics)
# Autora: Mónica Johanna Bautista Hurtado, grupo 47, curso 203008069 UNAD
# Presenta el EDA de la Tarea 3 para una audiencia no técnica.

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

st.set_page_config(page_title="Retiro de empleados IBM HR", layout="wide")
sns.set_theme(style="whitegrid")  # estilo de fondo con cuadrícula para todos los gráficos


# Carga el CSV una sola vez (caché) y crea columnas en español para mostrar al usuario
@st.cache_data
def cargar_datos():
    df = pd.read_csv("empleados_ibm_hr.csv")
    df["Retiro"] = df["Attrition"].map({"Yes": "Se retiró", "No": "Permanece"})
    df["HorasExtra"] = df["OverTime"].map({"Yes": "Sí", "No": "No"})
    df["Departamento"] = df["Department"].map({
        "Sales": "Ventas",
        "Research & Development": "Investigación y Desarrollo",
        "Human Resources": "Recursos Humanos",
    })
    # Mismos rangos de edad usados en la Tarea 3
    df["GrupoEdad"] = pd.cut(df["Age"], bins=[17, 29, 39, 49, 60],
                             labels=["18-29", "30-39", "40-49", "50-60"])
    return df


# Prueba t de Welch de la Tarea 3 (Parte 1): compara el ingreso de quienes se retiraron
# con el de quienes permanecen, sin suponer varianzas iguales (equal_var=False)
@st.cache_data
def prueba_welch(df):
    retirados = df.loc[df["Attrition"] == "Yes", "MonthlyIncome"]
    permanecen = df.loc[df["Attrition"] == "No", "MonthlyIncome"]
    t, p = stats.ttest_ind(retirados, permanecen, equal_var=False)
    return retirados, permanecen, t, p


df = cargar_datos()

st.title("¿Por qué se retiran los empleados? Análisis del dataset IBM HR Analytics")
st.caption("Tablero construido a partir del análisis exploratorio de la Tarea 3. "
           "Datos: IBM HR Analytics Employee Attrition (1.470 empleados, 35 variables).")

# ---------------- Filtros ----------------
with st.sidebar:
    st.header("Filtros")
    deptos = st.multiselect("Departamento", sorted(df["Departamento"].unique()),
                            placeholder="Todos",
                            help="Si no selecciona ninguno, se muestran todos.")
    horas = st.selectbox("¿Trabaja horas extra?", ["Todos", "Sí", "No"])
    edad = st.slider("Rango de edad", int(df["Age"].min()), int(df["Age"].max()),
                     (int(df["Age"].min()), int(df["Age"].max())))
    ingreso = st.slider("Ingreso mensual (USD)", 1000, 20000, (1000, 20000), step=500)
    st.caption("Todos los gráficos y métricas se actualizan con estos filtros.")

# Aplicación de los filtros: f es el DataFrame filtrado que usan las métricas, la tabla y los gráficos
f = df[df["Age"].between(*edad) & df["MonthlyIncome"].between(*ingreso)]
if deptos:  # multiselect vacío = todos los departamentos
    f = f[f["Departamento"].isin(deptos)]
if horas != "Todos":
    f = f[f["HorasExtra"] == horas]

# Si la combinación de filtros no deja registros se avisa y se detiene la app
if f.empty:
    st.warning("No hay empleados con esa combinación de filtros. Amplíe los rangos.")
    st.stop()

tab1, tab2, tab3, tab4 = st.tabs(["Exploración de datos", "Visualizaciones",
                                  "Validación estadística", "Hallazgos"])

# ---------------- Exploración ----------------
with tab1:
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Empleados", f"{len(f):,}".replace(",", "."))
    c2.metric("Ingreso medio", f"${f['MonthlyIncome'].mean():,.0f}")
    c3.metric("Desviación estándar", f"${f['MonthlyIncome'].std():,.0f}")
    c4.metric("Edad promedio", f"{f['Age'].mean():.1f} años")
    # La diferencia frente al total solo se muestra cuando hay filtros activos
    tasa = (f["Attrition"] == "Yes").mean() * 100
    tasa_total = (df["Attrition"] == "Yes").mean() * 100
    c5.metric("Tasa de retiro", f"{tasa:.1f} %",
              delta=f"{tasa - tasa_total:+.1f} pts vs. total" if len(f) < len(df) else None,
              delta_color="inverse")
    # Columnas que se muestran en la tabla, con nombres en español mediante column_config
    columnas = ["EmployeeNumber", "Age", "Departamento", "JobRole", "JobLevel",
                "MonthlyIncome", "HorasExtra", "YearsAtCompany", "Retiro"]
    st.dataframe(
        f[columnas], width="stretch", hide_index=True,
        column_config={
            "EmployeeNumber": "Empleado",
            "Age": "Edad",
            "JobRole": "Cargo",
            "JobLevel": "Nivel del cargo",
            "MonthlyIncome": st.column_config.NumberColumn("Ingreso mensual", format="$%d"),
            "HorasExtra": "Horas extra",
            "YearsAtCompany": "Años en la empresa",
        },
    )
    st.download_button("Descargar datos filtrados (CSV)",
                       f[columnas].to_csv(index=False).encode("utf-8"),
                       "empleados_filtrados.csv", "text/csv")

# ---------------- Visualizaciones ----------------
with tab2:
    # Gráficos de la Tarea 3, Parte 3, ahora calculados sobre los datos filtrados
    col_a, col_b = st.columns(2)
    with col_a:
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.histplot(f["MonthlyIncome"], bins=30, kde=True, color="#2a6f97", ax=ax)
        ax.set_title("Distribución del ingreso mensual")
        ax.set_xlabel("Ingreso mensual (USD)")
        ax.set_ylabel("Número de empleados")
        st.pyplot(fig)
        plt.close(fig)
    with col_b:
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.boxplot(data=f, x="Retiro", y="MonthlyIncome", hue="Retiro",
                    palette={"Permanece": "#2a6f97", "Se retiró": "#d1495b"}, legend=False, ax=ax)
        ax.set_title("Ingreso mensual según si el empleado se retiró")
        ax.set_xlabel("")
        ax.set_ylabel("Ingreso mensual (USD)")
        st.pyplot(fig)
        plt.close(fig)

    col_c, col_d = st.columns(2)
    with col_c:
        # Porcentaje de empleados que se retiraron en cada grupo de edad
        tasa_edad = (f.groupby("GrupoEdad", observed=True)["Attrition"]
                     .apply(lambda s: (s == "Yes").mean() * 100).reset_index())
        fig, ax = plt.subplots(figsize=(6, 4))
        sns.barplot(data=tasa_edad, x="GrupoEdad", y="Attrition", color="#d1495b", ax=ax)
        ax.set_title("Porcentaje de retiro por grupo de edad")
        ax.set_xlabel("Edad")
        ax.set_ylabel("% que se retiró")
        st.pyplot(fig)
        plt.close(fig)
    with col_d:
        fig, ax = plt.subplots(figsize=(6, 4))
        # JobLevel solo tiene 5 valores; stripplot evita que los puntos queden encimados
        sns.stripplot(data=f, x="JobLevel", y="MonthlyIncome", hue="Retiro", alpha=0.5,
                      palette={"Permanece": "#2a6f97", "Se retiró": "#d1495b"}, ax=ax)
        ax.set_title("Nivel del cargo frente a ingreso mensual")
        ax.set_xlabel("Nivel del cargo (1 = inicial, 5 = directivo)")
        ax.set_ylabel("Ingreso mensual (USD)")
        st.pyplot(fig)
        plt.close(fig)

    # Mapa de calor de correlaciones entre variables numéricas
    numericas = ["Age", "MonthlyIncome", "JobLevel", "TotalWorkingYears",
                 "YearsAtCompany", "DistanceFromHome"]
    nombres = ["Edad", "Ingreso", "Nivel", "Años de experiencia", "Años en la empresa",
               "Distancia a casa"]
    fig, ax = plt.subplots(figsize=(8, 5))
    corr = f[numericas].corr()
    corr.index = corr.columns = nombres
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1, ax=ax)
    ax.set_title("Qué tanto se mueven juntas las variables (1 = mucho, 0 = nada)")
    st.pyplot(fig)
    plt.close(fig)

# ---------------- Validación estadística ----------------
with tab3:
    st.subheader("¿Los empleados que se retiran ganan menos?")
    # Se usa df completo (no el filtrado) para que el resultado sea el mismo de la Tarea 3
    retirados, permanecen, t, p = prueba_welch(df)
    c1, c2, c3 = st.columns(3)
    c1.metric("Ingreso medio de quienes se retiraron", f"${retirados.mean():,.0f}")
    c2.metric("Ingreso medio de quienes permanecen", f"${permanecen.mean():,.0f}")
    c3.metric("Diferencia", f"${permanecen.mean() - retirados.mean():,.0f}")
    st.markdown(
        f"""
En la Tarea 3 se aplicó una prueba t de Welch para comparar el ingreso mensual de los
237 empleados que se retiraron con el de los 1.233 que siguen en la empresa
(t = {t:.2f}, valor p = {p:.1e}).

**En palabras sencillas:** quienes se fueron ganaban en promedio unos
${permanecen.mean() - retirados.mean():,.0f} dólares menos al mes. La probabilidad de que una
diferencia así aparezca solo por casualidad es prácticamente nula, así que se puede
confiar en que la brecha es real. Esto no prueba que el salario sea la causa del retiro;
indica que el ingreso bajo y el retiro suelen aparecer juntos.
"""
    )
    st.caption("La prueba se calcula sobre los 1.470 empleados, igual que en la Tarea 3. "
               "Los filtros no la modifican.")
    fig, ax = plt.subplots(figsize=(7, 3.5))
    # Curvas de densidad del ingreso para los dos grupos
    sns.kdeplot(permanecen, fill=True, label="Permanecen", color="#2a6f97", ax=ax)
    sns.kdeplot(retirados, fill=True, label="Se retiraron", color="#d1495b", ax=ax)
    ax.set_xlabel("Ingreso mensual (USD)")
    ax.set_ylabel("Proporción de empleados")
    ax.set_title("Los que se retiran se concentran en los ingresos más bajos")
    ax.legend()
    st.pyplot(fig)
    plt.close(fig)

# ---------------- Hallazgos ----------------
with tab4:
    # Narrativa para audiencia no técnica: las cuatro preguntas de la guía en orden
    st.subheader("¿Qué analicé?")
    st.write(
        "Revisé la información de 1.470 empleados de una empresa ficticia creada por IBM para "
        "estudiar la rotación de personal. Para cada persona hay datos de edad, departamento, "
        "cargo, salario, años en la empresa, horas extra y si renunció o no. En total se fue "
        "el 16 % de la plantilla, unas 16 de cada 100 personas."
    )
    st.subheader("¿Qué encontré?")
    st.write(
        "Quienes se van ganan menos: su salario promedio es cerca de 2.000 dólares más bajo "
        "que el de quienes se quedan. Los más jóvenes se van más: entre los 18 y los 29 años "
        "renuncian 28 de cada 100, casi el doble del promedio. Las horas extra también pesan: "
        "entre quienes las hacen se retiran 31 de cada 100, frente a 10 de cada 100 entre "
        "quienes no. Por último, el salario sube de forma muy pareja con el nivel del cargo. "
        "Los empleados de cargos más altos casi siempre ganan más, así que conocer el nivel "
        "de una persona permite tener una idea bastante cercana de su sueldo. Eso no quiere "
        "decir que ascender a alguien por sí solo explique su salario; los dos datos van de "
        "la mano, pero en el sueldo también influyen la experiencia y el tipo de cargo."
    )
    col1, col2 = st.columns(2)
    with col1:
        # Gráfico 1 de la narrativa: retiro según horas extra
        tasa_he = (df.groupby("HorasExtra")["Attrition"]
                   .apply(lambda s: (s == "Yes").mean() * 100).reindex(["No", "Sí"]))
        fig, ax = plt.subplots(figsize=(5, 3.5))
        ax.bar(["No hace horas extra", "Hace horas extra"], tasa_he.values,
               color=["#2a6f97", "#d1495b"])
        for i, v in enumerate(tasa_he.values):
            ax.text(i, v + 0.8, f"{v:.0f} de cada 100", ha="center")
        ax.set_ylabel("De cada 100 empleados, cuántos se fueron")
        ax.set_title("Quienes hacen horas extra renuncian tres veces más")
        ax.set_ylim(0, 40)
        st.pyplot(fig)
        plt.close(fig)
    with col2:
        # Gráfico 2 de la narrativa: salario promedio por nivel del cargo
        sal_nivel = df.groupby("JobLevel")["MonthlyIncome"].mean()
        fig, ax = plt.subplots(figsize=(5, 3.5))
        ax.plot(sal_nivel.index, sal_nivel.values, marker="o", color="#2a6f97")
        ax.set_xticks([1, 2, 3, 4, 5])
        ax.set_xlabel("Nivel del cargo (1 = inicial, 5 = directivo)")
        ax.set_ylabel("Salario promedio (USD)")
        ax.set_title("A mayor nivel del cargo, mayor salario")
        st.pyplot(fig)
        plt.close(fig)
    st.subheader("¿Qué significa?")
    st.write(
        "El retiro se concentra en un perfil reconocible: personas jóvenes, en cargos de "
        "entrada, con salarios bajos y que trabajan horas extra. Estos datos muestran que esas "
        "condiciones coinciden con más renuncias, no que las causen; aun así, sirven para "
        "saber a qué grupo prestarle atención primero."
    )
    st.subheader("¿Qué se recomendaría?")
    st.write(
        "1. Revisar la carga de horas extra en los equipos donde es habitual y repartirla mejor.\n"
        "2. Comparar los salarios de los cargos de nivel 1 con el mercado, porque allí está la "
        "mayor parte de las renuncias.\n"
        "3. Crear un plan de acompañamiento y crecimiento para los empleados menores de 30 años "
        "durante sus primeros años en la empresa.\n"
        "4. Hacer entrevistas de salida para confirmar los motivos reales, ya que estos datos "
        "muestran tendencias pero no las razones de cada persona."
    )

st.divider()
st.caption("Mónica Johanna Bautista Hurtado · Programación para el análisis de datos (203008069) · "
           "Grupo 47 · UNAD · Diciembre de 2026")
