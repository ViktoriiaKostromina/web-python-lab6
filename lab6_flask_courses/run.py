from webapp import create_app
from webapp.extensions import db
from webapp.seed import seed_database


app = create_app()


@app.cli.command("seed-data")
def seed_data_command():
    seed_database()
    print("Initial data created successfully.")


@app.cli.command("init-db")
def init_db_command():
    db.create_all()
    seed_database()
    print("Database tables created and initial data added.")


if __name__ == "__main__":
    app.run(debug=True)
