from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

materias = [
    {
        "id": 1,
        "nombre": "Modelado y Análisis",
        "calificacion": 8.8,
        "asistencia": 92,
        "tareas_pendientes": 1,
    },
    {
        "id": 2,
        "nombre": "Bases de Datos",
        "calificacion": 9.1,
        "asistencia": 95,
        "tareas_pendientes": 0,
    },
    {
        "id": 3,
        "nombre": "Inglés Técnico",
        "calificacion": 7.4,
        "asistencia": 78,
        "tareas_pendientes": 2,
    },
]


def resumir_materias():
    if not materias:
        return {
            "promedio_general": 0.0,
            "asistencia_promedio": 0.0,
            "total_tareas_pendientes": 0,
        }

    promedio_general = round(
        sum(m["calificacion"] for m in materias) / len(materias), 2
    )
    asistencia_promedio = round(
        sum(m["asistencia"] for m in materias) / len(materias), 1
    )
    total_tareas = sum(m["tareas_pendientes"] for m in materias)
    return {
        "promedio_general": promedio_general,
        "asistencia_promedio": asistencia_promedio,
        "total_tareas_pendientes": total_tareas,
    }


def enriquecer_materia(m):
    en_riesgo = m["calificacion"] < 7.0 or m["asistencia"] < 80
    return {
        **m,
        "en_riesgo": en_riesgo,
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/estado", methods=["GET"])
def obtener_estado():
    return jsonify({
        "materias": [enriquecer_materia(m) for m in materias],
        "resumen": resumir_materias(),
    })


@app.route("/api/materias", methods=["POST"])
def agregar_materia():
    data = request.get_json()
    nuevo_id = max([m["id"] for m in materias], default=0) + 1
    nueva = {
        "id": nuevo_id,
        "nombre": data["nombre"].strip(),
        "calificacion": float(data["calificacion"]),
        "asistencia": int(data["asistencia"]),
        "tareas_pendientes": int(data.get("tareas_pendientes", 0)),
    }
    materias.append(nueva)
    return jsonify({
        "materias": [enriquecer_materia(m) for m in materias],
        "resumen": resumir_materias(),
    }), 201


@app.route("/api/materias/<int:mat_id>/tarea", methods=["POST"])
def ajustar_tarea(mat_id):
    data = request.get_json()
    delta = int(data.get("delta", -1))
    for m in materias:
        if m["id"] == mat_id:
            m["tareas_pendientes"] = max(0, m["tareas_pendientes"] + delta)
            return jsonify({
                "materias": [enriquecer_materia(x) for x in materias],
                "resumen": resumir_materias(),
            })
    return jsonify({"error": "Materia no encontrada"}), 404


@app.route("/api/materias/<int:mat_id>", methods=["DELETE"])
def eliminar_materia(mat_id):
    global materias
    materias = [m for m in materias if m["id"] != mat_id]
    return jsonify({
        "materias": [enriquecer_materia(m) for m in materias],
        "resumen": resumir_materias(),
    })


if __name__ == "__main__":
    app.run(debug=True)