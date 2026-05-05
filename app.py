from flask import Flask, request, redirect, render_template, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'Unaclavesecreta'

def get_db_connection():
    conn = sqlite3.connect('instituto.db')
    return conn

# Función para conectar a la base de datos
def get_db_connection():
    conn = sqlite3.connect("instituto.db")
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    return redirect(url_for("estudiantes"))

@app.route("/estudiantes")
def estudiantes():
    conn = get_db_connection()
    estudiantes = conn.execute('SELECT * FROM estudiantes').fetchall()
    conn.close()
    return render_template('estudiantes.html', estudiantes=estudiantes)

@app.route("/estudiantes/nuevo" ,methods=['GET','POST'])
def nuevo_estudiante():
    if request.method == 'POST':
        # Leer contenido del formulario
        nombre = request.form['nombre']
        apellidos = request.form['apellidos']
        fecha_nacimiento = request.form['fecha_nacimiento']

        conn = get_db_connection()
        conn.execute("INSERT INTO estudiantes (nombre, apellidos,fecha_nacimiento) VALUES (?,?,?)",
        (nombre, apellidos,fecha_nacimiento))
        
        conn.commit()
        conn.close()
        flash('Estudiante agregado correctamente','success')
        return redirect(url_for('estudiantes'))

    return render_template('form_estudiante.html')

@app.route('/estudiantes/editar/<int:id>', methods=['GET', 'POST'])
def editar_estudiante(id):
    conn = get_db_connection()
    estudiante = conn.execute("SELECT * FROM estudiantes WHERE id = ?", (id,)).fetchone()
    if request.method == 'POST':
        nombre = request.form['nombre']
        apellidos = request.form['apellidos']
        fecha_nacimiento = request.form['fecha_nacimiento']

        conn.execute(
            """
            UPDATE estudiantes 
            SET nombre = ?, apellidos = ?, fecha_nacimiento = ?
            WHERE id = ?
            """,
            (nombre, apellidos, fecha_nacimiento, id)
        )
        conn.commit()
        conn.close()
        flash('Estudiante actualizado', 'success')
        return redirect(url_for('estudiantes'))

    return render_template('form_estudiante.html', estudiante=estudiante)

@app.route('/estudiantes/eliminar/<int:id>')
def eliminar_estudiante(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM estudiantes WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    
    flash('Estudiante eliminado correctamente', 'success')
    return redirect(url_for('estudiantes'))

## rutas para cursos
@app.route("/cursos")
def cursos():
    conn = get_db_connection()
    cursos = conn.execute('SELECT * FROM cursos').fetchall()
    conn.close()
    return render_template('cursos.html', cursos=cursos)

@app.route("/curso/nuevo" ,methods=['GET','POST'])
def nuevo_curso():
    if request.method == 'POST':
        # Leer contenido del formulario
        descripcion = request.form['descripcion']
        horas = request.form['horas']

        conn = get_db_connection()
        conn.execute("INSERT INTO cursos (descripcion, horas) VALUES (?,?)",
        (descripcion, horas))
        
        conn.commit()
        conn.close()
        flash('Curso agregado correctamente','success')
        return redirect(url_for('cursos'))

    return render_template('form_curso.html') 

@app.route('/curso/editar/<int:id>', methods=['GET', 'POST'])
def editar_curso(id):
    conn = get_db_connection()
    curso = conn.execute("SELECT * FROM cursos WHERE id = ?", (id,)).fetchone()
    if request.method == 'POST':
        descripcion = request.form['descripcion']
        horas = request.form['horas']

        conn.execute("UPDATE cursos SET descripcion = ?, horas = ? WHERE id = ?",
                     (descripcion, horas, id))
        conn.commit()
        conn.close()
        flash('Curso actualizado', 'success')
        return redirect(url_for('cursos'))

    return render_template('form_curso.html', curso=curso)

@app.route('/curso/eliminar/<int:id>')
def eliminar_curso(id):
    conn = get_db_connection()
    conn.execute("DELETE FROM cursos WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    
    flash('Curso eliminado correctamente', 'success')
    return redirect(url_for('cursos'))

## rutas para inscripciones
@app.route("/inscripciones")
def inscripciones():
    conn = get_db_connection()
    inscripciones = conn.execute(
        """
        SELECT i.id,
               i.fecha,
               e.nombre || ' ' || e.apellidos as estudiante,
               c.descripcion as curso
        FROM inscripciones i
        JOIN estudiantes e ON i.estudiante_id = e.id
        JOIN cursos c ON i.curso_id = c.id
        """
    ).fetchall() 
    
    conn.close()
    return render_template('inscripciones.html', inscripciones=inscripciones)

@app.route('/inscripcion/nueva', methods=['GET', 'POST'])
def nueva_inscripcion():
    conn = get_db_connection()
    # En caso que sea POST , consolidar la inscripcion
    if request.method == 'POST':
        fecha = request.form['fecha']
        estudiante_id = request.form['estudiante_id']
        curso_id = request.form['curso_id']
        
        conn.execute(
            """
            INSERT INTO inscripciones
            (fecha,estudiante_id, curso_id ) 
            VALUES (?, ?, ?) 
            """,
            (fecha,estudiante_id, curso_id)
            
        )   
        conn.commit()
        conn.close()
        return redirect(url_for('inscripciones'))
           
    # En caso de GET enviar datos para mostrar el formulario de inscripcion  
    estudiantes = conn.execute(
        """
        SELECT id, concat(nombre, ' ' ,apellidos) as nombre
        FROM estudiantes
        """
        ).fetchall()
    cursos = conn.execute(
        """
        SELECT id, descripcion FROM cursos
        """
    ).fetchall() 
    conn.close()
    return render_template('form_inscripcion.html', estudiantes=estudiantes, cursos=cursos)

@app.route('/inscripcion/editar/<int:id>', methods=['GET', 'POST'])
def editar_inscripcion(id):
    conn = get_db_connection()

    inscripcion = conn.execute(
        "SELECT * FROM inscripciones WHERE id = ?",
        (id,)
    ).fetchone()

    if request.method == 'POST':
        fecha = request.form['fecha']
        curso_id = request.form['curso_id']
        estudiante_id = request.form['estudiante_id']

        conn.execute("""
            UPDATE inscripciones 
            SET fecha = ?, curso_id = ?, estudiante_id = ?
            WHERE id = ?
        """, (fecha, curso_id, estudiante_id, id))

        conn.commit()
        conn.close()
        return redirect(url_for('inscripciones'))

    estudiantes = conn.execute("""
        SELECT id, nombre || ' ' || apellidos as nombre
        FROM estudiantes
    """).fetchall()

    cursos = conn.execute("""
        SELECT id, descripcion FROM cursos
    """).fetchall()

    conn.close()

    return render_template(
        'form_inscripcion.html',
        inscripcion=inscripcion,
        estudiantes=estudiantes,
        cursos=cursos
    )

@app.route('/inscripcion/eliminar/<int:id>')
def eliminar_inscripcion(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM inscripciones WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('inscripciones'))


if __name__ == "__main__":
    app.run(debug=True)