from datetime import date
from flask import Flask, jsonify, request, render_template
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

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT NOT NULL,
            amount INTEGER NOT NULL,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            user_id INTEGER,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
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


#GET http://127.0.0.1:5000/api/users
@app.get("/api/users")
def get_users():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row # Allows columns values to be retrieved by name, row["username"]
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users")
    rows = cursor.fetchall()
    connection.close()

    print(dict(rows[0]))

    users = []
    for row in rows:
        print (dict(row))
        users.append(dict(row))

    return jsonify({
        "success:" : True,
        "message" : "Uers retrieved successfully",
        "data" : users
    }), 200


#GET http://127.0.0.1:5000/api/users/<>
@app.get("/api/users/<int:user_id>")
def get_user_by_id(user_id):
    print(user_id)

    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute ("SELECT id, username FROM users WHERE id = ?" , (user_id,))
    row = cursor.fetchone()

    if not row:
        connection.close()
        return jsonify({
            "success" : False,
            "message" : "User not found"
        }), 404

    print(dict(row))
    user_information = dict (row)
    connection.close

    return jsonify ({
        "success": True,
        "message" : "Working on it",
        "data" : user_information
    }), 200


#UPDATE http://127.0.0.1:5000/api/users/<>
@app.put("/api/users/<int:user_id>")
def update_user_by_id(user_id):
    updated_user = request.get_json()
    user_name = updated_user["username"]
    password = updated_user["password"]

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    # validation
    cursor.execute ("SELECT id FROM users WHERE id=?",(user_id,))
    row = cursor.fetchone()

    if not row:
        connection.close()
        return jsonify({
            "success" : False,
                "message" : "User not found"
        }), 404

    cursor.execute("UPDATE users SET username = ?, password = ? WHERE id = ?", (user_name, password, user_id))

    connection.commit()
    connection.close()

    return jsonify({
        "success" : True,
        "message" : "User updated successfully"
    }), 200    


#DELETE https://127.0.0.1:5000/api/users/<>
@app.delete("/api/users/<int:user_id>")
def delete_user_by_id(user_id):

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()


    cursor.execute ("SELECT id FROM users WHERE id = ?", (user_id,))
    row = cursor.fetchone()

    if not row:
        connection.close()
        return jsonify({
            "success" : False,
            "message" : "User not found"
        }), 404

    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))

    connection.commit()
    connection.close()

    return jsonify({
        "success" : True,
        "messaage" : "user deleted succesfully"
    }), 200

#---EXPENSES---
@app.post("/api/expenses")
def create_expense():

    new_expense = request.get_json()
    title = new_expense["title"]
    description = new_expense["description"]
    amount = new_expense["amount"]
    date_expense = date.today()
    category = new_expense["category"]
    user_id = new_expense["user_id"]

    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    cursor.execute("""
    INSERT INTO expenses (title, description ,amount, date, category, user_id) VALUES (?, ?, ?, ?, ?, ?)
    """, (title, description, amount, date_expense, category, user_id))
    print(new_expense)

    connection.commit()
    connection.close()


    return jsonify({
        "success" : True,
        "message" : "Expense created successfully"
    }), 201

@app.get("/api/expenses/<int:expense_id>")
def expense_by_id(expense_id):
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    cursor =  connection.cursor()
    cursor.execute("SELECT * FROM expenses WHERE id = ?", (expense_id,))
    row = cursor.fetchone()

    if not row:
        connection.close()
        return jsonify({
            "success" : False,
            "message" : "expense not found"
        }), 404

    expense = (dict(row))

    connection.close()

    return jsonify({
        "success" : True,
        "message" : "data retrieved",
        "data" : expense 
    })

#--Assignment 3---

@app.get("/api/expenses")
def get_expenses():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row 
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM expenses")
    rows = cursor.fetchall()

    expenses = []

    for row in rows:
        expenses.append(dict(row))

    connection.close()

    return jsonify({
        "success" : True,
        "message" : "expenses retrieved",
        "data" : expenses
    }), 200

@app.put("/api/expenses/<int:expense_id>")
def update_expense(expense_id):
    updated_expense = request.get_json()
    updated_expense["expense_id"] = expense_id # allows use of named parameters in execute
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("SELECT id, category FROM EXPENSES where id=?", (expense_id,))
    row = cursor.fetchone()

    if not row:
        return jsonify({"success": False, "message": "expense not found"}), 404  
    elif updated_expense["category"] not in ("Food", "Education", "Entertainment"): # verify category is valid  
        return jsonify({"success": False, "message": "wrong category"}), 404  
    
    cursor.execute("""UPDATE expenses SET title=:title, 
    description=:description, 
    amount = :amount, 
    date = :date, 
    category = :category, 
    user_id = :user_id 
    WHERE id = :expense_id""", (updated_expense))

    connection.commit()
    connection.close()

    return jsonify({"success": True, "message": "expense updated"}), 200

@app.delete("/api/expenses/<int:expense_id>")
def delete_expense(expense_id):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))

    connection.commit()
    connection.close()

    return jsonify({"success": True, "message": "expense deleted"}), 200

#-- FRONT END--
@app.get("/")
@app.get("/home")
@app.get("/index")
def home():
    my_name = "John"
    return render_template("home.html" , name=my_name)


@app.get("/contact")
def contact():
    return render_template("contact.html")


@app.get("/about")
def about():
    return render_template("about.html")


@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


init_db()
app.run (debug=True)