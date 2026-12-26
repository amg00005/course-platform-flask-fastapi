"""Guarda en docs/ una copia estática de la web para GitHub Pages.

Necesita la API y MySQL en marcha, con los datos de database/seed_data.sql.
"""
import os
import re
import shutil
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "frontend_app"))
import app as web  # noqa: E402

PUBLICAS = {"/": "index", "/courses": "cursos", "/login": "login", "/signup": "registro"}
PRIVADAS = {"/perfil": "perfil", "/admin": "admin"}
for i in range(1, 5):
    PUBLICAS[f"/course/{i}"] = f"curso-{i}"
    PRIVADAS[f"/curso/{i}/usuarios"] = f"inscritos-{i}"
TODAS = {**PUBLICAS, **PRIVADAS, "/logout": "index"}
AVISO = """<div style="background:#111;color:#fff;text-align:center;padding:.5rem 1rem;font-weight:600">Proyecto universitario. Demo sin servidor: no se envía ni se guarda nada. <a href="cursos.html" style="color:#ff8a73">Cursos</a> · <a href="perfil.html" style="color:#ff8a73">Perfil de ejemplo</a> · <a href="admin.html" style="color:#ff8a73">Panel de ejemplo</a></div>"""
JS = """<script>document.querySelectorAll("form").forEach(f => f.addEventListener("submit", e => { e.preventDefault(); showNotification("Demo", "Aquí se enviaría el formulario.", "info"); }));</script></body>"""

docs = os.path.join(RAIZ, "docs")
shutil.rmtree(docs, ignore_errors=True)
shutil.copytree(os.path.join(RAIZ, "frontend_app", "static"), os.path.join(docs, "static"))
open(os.path.join(docs, ".nojekyll"), "w").close()


def guardar(cliente, paginas):
    for ruta, nombre in paginas.items():
        r = cliente.get(ruta)
        assert r.status_code == 200, (ruta, r.status_code)
        h = re.sub(r'(src|href)="/static/', r'\1="static/', r.get_data(as_text=True))
        for otra, destino in sorted(TODAS.items(), key=lambda x: -len(x[0])):
            h = re.sub(rf'href="{re.escape(otra)}"', f'href="{destino}.html"', h)
        h = h.replace("<body>", "<body>" + AVISO).replace("</body>", JS)
        with open(os.path.join(docs, nombre + ".html"), "w", encoding="utf-8") as f:
            f.write(h)


guardar(web.app.test_client(), PUBLICAS)
alumno = web.app.test_client()
alumno.post("/login", data={"email": "pepe@correo.com", "passw": "1234"})
admin = web.app.test_client()
admin.post("/login", data={"email": "super@admin.com", "passw": "1234"})
guardar(alumno, {k: v for k, v in PRIVADAS.items() if k != "/admin"})
guardar(admin, {"/admin": "admin"})
print("Demo creada en docs/")
