from flask import Flask, jsonify, request
from sqlalchemy import create_engine, URL, text
from sqlalchemy.orm import sessionmaker

url = URL.create(
    drivername="postgresql+psycopg2",
    host="localhost",
    port="5432",
    username="postgres",
    password="wester11",
    database="pythonprojekt"
)

engine = create_engine(url)
app = Flask(__name__)
Session = sessionmaker(bind=engine)

@app.get('/users')
def get_users():
    with Session() as session:
        result = session.execute(text("SELECT * FROM users")).fetchall()
        users_list = [{"id": row.id, "name": row.name, "email": row.email} for row in result]

    return jsonify(users_list), 200

@app.post('/users')
def create_user():
    if not request.is_json:
        return jsonify({"error": "Invalid request."}), 400

    data = request.get_json()
    name = data.get('name')
    password = data.get('password')
    email = data.get('email')

    if not name or not password or not email:
        return jsonify({"error": "Invalid input. Please fill in all fields."}), 400

    with Session() as session:
        result = session.execute(text("SELECT * FROM users WHERE email = :email"), {"email": email}).fetchone()
        if result:
            return jsonify({"error": "Email already in use."}), 409

        session.execute(
            text("INSERT INTO users (name, password, email) VALUES (:name, :password, :email)"),
            {"name": name, "password": password, "email": email}
        )
        session.commit()

    return jsonify({"message": f"User '{name}' created successfully"}), 201

@app.get('/products')
def get_products():
    with Session() as session:
        result = session.execute(text("SELECT * FROM products")).fetchall()
        products_list = [
            {
                "id": row.id,
                "name": row.name,
                "price": row.price,
                "stock": row.stock
            } for row in result
        ]

    return jsonify(products_list), 200

@app.get('/products/<int:product_id>')
def det_product(product_id):
    with Session() as session:
        result = session.execute(
            text("SELECT * FROM products WHERE id = :id"),
            {"id": product_id}
        ).fetchone()

        if not result:
            return jsonify({"message": f"No product found with id {product_id}."}), 404

        product = {
            "id": result.id,
            "name": result.name,
            "price": result.price,
            "stock": result.stock
        }

    return jsonify(product), 200

@app.post('/products')
def create_product():
    with Session() as session:
        data = request.get_json()
        name = data.get("name")
        price = data.get("price")
        stock = data.get("stock")

        if not name or not price or not stock:
            return jsonify({"message": "Please provide all required fields."}), 400

        result = session.execute(text("""INSERT INTO products (name, price, stock) 
                                          VALUES (:name, :price, :stock) RETURNING *
                                       """),
                                  {"name": name, "price": price, "stock": stock})
        new_product = result.mappings().first()
        print(new_product)
        session.commit()

    return jsonify({"message": f"Product '{name}' was created successfully."}), 201

@app.delete('/products/<int:product_id>')
def delete_product(product_id):
    with Session() as session:
        session.execute(text("DELETE FROM products WHERE id = :id"),
                        {"id": product_id})
        session.commit()

    return jsonify({"message": f"Product with id {product_id} was deleted."}), 201
