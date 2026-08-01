from flask import Flask, jsonify, request
import sqlite3

app = Flask(__name__) #Instance of flask

DB_NAME = "budget_manager.db"

def init_db():
    connection = sqlite3.connect(DB_NAME) #open a connection to the DB named budget_manager.db
    cursor = connection.cursor() # Creates a cursor/tool that lets you send command to the DB (SELECT, INSERT,...)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL)

""")

    connection.commit () # Save changes to the DB
    connection.close() # Close the connection to the DB

@app.get("/api/health")
def health_check():
    return jsonify({
        "status": "OK"
    }), 201 # Created

#---USERS---
@app.post("/api/users")
def register():
    new_user = request.get_json()
    print(new_user)

    username = new_user["username"]
    password = new_user["password"]

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    connection.commit()
    connection.close()
    
    return jsonify({
        "success" : True,
        "message" : "User created succesfully"
    }), 201 # Created


init_db()
app.run (debug=True)