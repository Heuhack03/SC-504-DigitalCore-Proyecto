# DigitalCore - SC-504 Avance 2

Implementación independiente de la plataforma de gestión de casos de TI de DigitalCore. El proyecto conserva el modelo relacional aprobado en el Avance 1: 14 tablas, Oracle Cloud, Python, Flask y `python-oracledb`.

## Seguridad

No se incluyen wallet, certificados, `.env`, contraseñas ni datos de conexión. Cree su configuración local desde `.env.example` y coloque su wallet descomprimido en `wallet/`. Ambos elementos están ignorados por Git.

## Estructura

- `database/`: scripts Oracle SQL y PL/SQL ejecutables en orden.
- `app.py`: aplicación Flask con inicio de sesión, panel de prioridades y registro de casos.
- `db.py`: único punto de acceso a Oracle; invoca procedimientos, nunca construye consultas SQL de negocio.
- `docs/`: instrucciones, estado y checklist de la rúbrica.
- `tests/`: comprobaciones estáticas que no requieren una cuenta Oracle.

## Instalación local

1. Cree y active un entorno virtual: `python -m venv .venv` y active según su sistema.
2. Instale dependencias: `python -m pip install -r requirements.txt`.
3. Copie `.env.example` a `.env`, complete los valores y coloque el wallet en `wallet/`.
4. En Oracle SQL Developer, conectado con el usuario del proyecto, ejecute `database/00_install.sql` con **Run Script (F5)**.
5. Valide la conexión: `python db.py`.
6. Inicie la aplicación: `python app.py`. Abra `http://127.0.0.1:5000/login` para la interfaz o `http://127.0.0.1:5000/health` para la prueba técnica.

Consulte `docs/SETUP.md` para la ejecución por etapas y `docs/STATUS.md` para qué fue probado.
