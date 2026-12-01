from app.bootstrap import create_app

app = create_app()


if __name__ == "__main__":
    # Permite ejecutar el servidor con: python -m app.main
    # (desde la raíz del proyecto, con el entorno virtual activado).
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
