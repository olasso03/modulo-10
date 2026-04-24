from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import requests
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")
app.config["SESSION_COOKIE_SECURE"] = os.getenv("FLASK_SECURE_COOKIES", "false").lower() == "true"

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

class BibliotecaAPIClient:
    """Cliente para comunicarse con la API RESTful"""
    
    def __init__(self, base_url=API_BASE_URL):
        self.base_url = base_url.rstrip("/")
        self.timeout = 5

    def _request(self, method, endpoint, **kwargs):
        """Realizar una solicitud HTTP a la API"""
        url = f"{self.base_url}{endpoint}"
        kwargs.setdefault("timeout", self.timeout)
        headers = kwargs.pop("headers", {})
        headers.setdefault("Accept", "application/json")
        kwargs["headers"] = headers

        try:
            response = requests.request(method, url, **kwargs)
            response.raise_for_status()
            if response.status_code == 204 or not response.text:
                return None
            try:
                return response.json()
            except ValueError:
                raise Exception("Respuesta inválida de la API")
        except requests.exceptions.HTTPError as e:
            status = e.response.status_code if e.response is not None else None
            detail = e.response.text if e.response is not None else str(e)
            raise Exception(f"Error en solicitud API ({status}): {detail}")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Error en solicitud API: {str(e)}")

    def obtener_libros(self, skip=0, limit=10, disponible=None):
        """Obtener lista de libros"""
        params = {"skip": skip, "limit": limit}
        if disponible is not None:
            params["disponible"] = disponible
        return self._request("GET", "/books", params=params)

    def obtener_libro(self, libro_id):
        """Obtener un libro específico"""
        return self._request("GET", f"/books/{libro_id}")

    def crear_libro(self, datos_libro):
        """Crear un nuevo libro"""
        return self._request("POST", "/books", json=datos_libro)

    def actualizar_libro(self, libro_id, datos_libro):
        """Actualizar un libro"""
        return self._request("PUT", f"/books/{libro_id}", json=datos_libro)

    def eliminar_libro(self, libro_id):
        """Eliminar un libro"""
        return self._request("DELETE", f"/books/{libro_id}")

    def buscar_por_titulo(self, titulo):
        """Buscar libros por título"""
        return self._request("GET", "/books/search/title", params={"titulo": titulo})

    def buscar_por_autor(self, autor):
        """Buscar libros por autor"""
        return self._request("GET", "/books/search/author", params={"autor": autor})

api_client = BibliotecaAPIClient()

@app.route("/")
def index():
    """Página principal"""
    try:
        libros = api_client.obtener_libros(limit=20)
        return render_template("index.html", libros=libros)
    except Exception as e:
        flash(f"Error al obtener libros: {str(e)}", "error")
        return render_template("index.html", libros=[])

@app.route("/libro/<int:libro_id>")
def detalle_libro(libro_id):
    """Página de detalle de un libro"""
    try:
        libro = api_client.obtener_libro(libro_id)
        return render_template("detalle_libro.html", libro=libro)
    except Exception as e:
        flash(f"Libro no encontrado: {str(e)}", "error")
        return redirect(url_for("index"))

@app.route("/nuevo_libro", methods=["GET", "POST"])
def nuevo_libro():
    """Crear un nuevo libro"""
    if request.method == "POST":
        try:
            datos = {
                "titulo": request.form.get("titulo"),
                "autor": request.form.get("autor"),
                "isbn": request.form.get("isbn"),
                "genero": request.form.get("genero"),
                "descripcion": request.form.get("descripcion"),
                "fecha_publicacion": request.form.get("fecha_publicacion"),
                "disponible": request.form.get("disponible") == "on"
            }
            libro_creado = api_client.crear_libro(datos)
            flash(f"Libro '{datos['titulo']}' creado exitosamente", "success")
            return redirect(url_for("detalle_libro", libro_id=libro_creado["id"]))
        except Exception as e:
            flash(f"Error al crear libro: {str(e)}", "error")
    
    return render_template("nuevo_libro.html")

@app.route("/editar_libro/<int:libro_id>", methods=["GET", "POST"])
def editar_libro(libro_id):
    """Editar un libro"""
    try:
        if request.method == "POST":
            datos = {
                "titulo": request.form.get("titulo"),
                "autor": request.form.get("autor"),
                "isbn": request.form.get("isbn"),
                "genero": request.form.get("genero"),
                "descripcion": request.form.get("descripcion"),
                "fecha_publicacion": request.form.get("fecha_publicacion"),
                "disponible": request.form.get("disponible") == "on"
            }
            api_client.actualizar_libro(libro_id, datos)
            flash("Libro actualizado exitosamente", "success")
            return redirect(url_for("detalle_libro", libro_id=libro_id))
        
        libro = api_client.obtener_libro(libro_id)
        return render_template("editar_libro.html", libro=libro)
    except Exception as e:
        flash(f"Error: {str(e)}", "error")
        return redirect(url_for("index"))

@app.route("/eliminar_libro/<int:libro_id>", methods=["POST"])
def eliminar_libro(libro_id):
    """Eliminar un libro"""
    try:
        api_client.eliminar_libro(libro_id)
        flash("Libro eliminado exitosamente", "success")
    except Exception as e:
        flash(f"Error al eliminar libro: {str(e)}", "error")
    
    return redirect(url_for("index"))

@app.route("/buscar", methods=["GET"])
def buscar():
    """Búsqueda de libros"""
    query = request.args.get("q", "").strip()
    tipo = request.args.get("tipo", "titulo")
    libros = []
    
    if query:
        try:
            if tipo == "titulo":
                libros = api_client.buscar_por_titulo(query)
            elif tipo == "autor":
                libros = api_client.buscar_por_autor(query)
        except Exception as e:
            flash(f"Error en búsqueda: {str(e)}", "error")
    
    return render_template("buscar.html", libros=libros, query=query, tipo=tipo)

@app.route("/api/health")
def health():
    """Verificar estado de la aplicación"""
    try:
        api_client._request("GET", "/health")
        return jsonify({"status": "healthy", "api": "connected"}), 200
    except Exception:
        return jsonify({"status": "unhealthy", "api": "disconnected"}), 503

@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404

@app.errorhandler(500)
def server_error(error):
    return render_template("500.html"), 500

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
