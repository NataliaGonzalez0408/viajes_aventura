# viajes_aventura

# Contexto del caso

La agencia **Viajes Aventura** necesita ordenar y conectar tres hitos funcionales en una solución integrada para sus operaciones y clientes.


En el diseño y entrega del proyecto se trabaja con estructura por capas, convención de código en inglés y mensajes al usuario en español, base de datos relacional con datos de ejemplo y validación de preguntas de negocio, además de gestión mediante ramas, Pull Requests revisados y trazabilidad en Jira.

## Cómo iniciar el proyecto

1. **Clonar el repositorio:**

git clone url_repositorio

2. **Crear el entorno virtual:** 

python -m venv .venv

source .venv/Scripts/activate

3. ** Entrar al visual Studio code:**

code .

4. ** instalar los requerimientos:**

pip install -r requirements.txt


5. ** Iniciar el proyecto de raiz:**
Importante: No ingreses a cd src para ejecutar el programa, ya que todas las importaciones internas utilizan el prefijo src..

python -m src.main

