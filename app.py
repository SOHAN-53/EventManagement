
import email

from flask import Flask, render_template, request, redirect, url_for
from db_connection import get_connection

app = Flask(__name__)


# Home page
@app.route("/")
def home():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM events")

    events = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template("index.html", events=events)


# Add event
@app.route("/add-event", methods=["GET", "POST"])
def add_event():

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        event_date = request.form["event_date"]
        venue = request.form["venue"]

        connection = get_connection()
        cursor = connection.cursor()

        query = """
        INSERT INTO events
        (title, description, event_date, venue)
        VALUES (%s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (title, description, event_date, venue)
        )

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("home"))

    return render_template("add_event.html")


# Register for event
@app.route('/register/<int:event_id>', methods=['GET', 'POST'])
def register(event_id):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM events WHERE event_id = %s",
        (event_id,)
    )

    event = cursor.fetchone()

    if event is None:
        cursor.close()
        connection.close()
        return "Event not found", 404

    if request.method == 'POST':

        name = request.form['name']
        phone = request.form['phone']

        query = """
            INSERT INTO registrations (name, phone, event_id)
            VALUES (%s, %s, %s)
        """

        cursor.execute(query, (name, phone, event_id))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for('my_events'))

    cursor.close()
    connection.close()

    return render_template('register.html', event=event)

    if event is None:
        cursor.close()
        connection.close()
        return "Event not found", 404

    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']

    query = """
        INSERT INTO registrations (name, phone, event_id)
        VALUES (%s, %s, %s)
    """

    cursor.execute(query, (name, phone, event_id))

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for('my_events'))



# View registrations
@app.route('/my-events')
def my_events():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("""
        SELECT registrations.*, events.title
        FROM registrations
        JOIN events
        ON registrations.event_id = events.event_id
    """)

    registrations = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        "my_events.html",
        registrations=registrations
    )


# Delete event
@app.route("/delete-event/<int:event_id>")
def delete_event(event_id):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM events WHERE event_id = %s",
        (event_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return redirect(url_for("home"))


# Edit event
@app.route("/edit-event/<int:event_id>", methods=["GET", "POST"])
def edit_event(event_id):

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        event_date = request.form["event_date"]
        venue = request.form["venue"]

        cursor.execute("""
            UPDATE events
            SET title=%s, description=%s,
                event_date=%s, venue=%s
            WHERE event_id=%s
        """, (title, description, event_date, venue, event_id))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("home"))

    cursor.execute(
        "SELECT * FROM events WHERE event_id = %s",
        (event_id,)
    )

    event = cursor.fetchone()

    cursor.close()
    connection.close()

    if event is None:
        return "Event not found", 404

    return render_template("edit_event.html", event=event)


if __name__ == "__main__":
    app.run(debug=True)
