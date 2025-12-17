from app import create_app
from app.extensions import db
from app.models import Role, User

app = create_app()

@app.cli.command("init-db")
def init_db():
    db.create_all()
    print("Database initialized.")

@app.cli.command("seed")
def seed():
    for name in ("petugas", "admin"):
        if not Role.query.filter_by(name=name).first():
            db.session.add(Role(name=name))
    db.session.commit()

    admin_role = Role.query.filter_by(name="admin").first()
    if admin_role and not User.query.filter_by(username="admin").first():
        admin = User(username="admin", full_name="Administrator", role=admin_role)
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()
        print("Admin user created: username='admin' / password='admin123'")
    else:
        print("Seed completed.")

@app.cli.command("create-user")
def create_user():
    import sys
    username = input("Username: ")
    full_name = input("Full Name: ")
    password = input("Password: ")
    role_name = input("Role (admin/petugas): ")
    
    if User.query.filter_by(username=username).first():
        print(f"User with username '{username}' already exists!")
        sys.exit(1)
    
    role = Role.query.filter_by(name=role_name).first()
    if not role:
        print(f"Role '{role_name}' not found!")
        sys.exit(1)
    
    user = User(username=username, full_name=full_name, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    print(f"User '{username}' created successfully!")


@app.cli.command("delete-user")
def delete_user():
    import sys
    from app.models import EarthquakeRecord
    
    identifier = input("Masukkan username atau nama lengkap pengguna yang akan dihapus: ").strip()
    
    user = User.query.filter_by(username=identifier).first()
    
    if not user:
        user = User.query.filter_by(full_name=identifier).first()
    
    if not user:
        print(f"Pengguna dengan username/nama '{identifier}' tidak ditemukan!")
        sys.exit(1)
    
    print(f"\nPengguna yang akan dihapus:")
    print(f"  Username: {user.username}")
    print(f"  Nama: {user.full_name}")
    print(f"  Role: {user.role.name if user.role else 'None'}")
    
    confirm = input("\nApakah Anda yakin ingin menghapus pengguna ini? (yes/no): ").strip().lower()
    if confirm not in ['yes', 'y', 'ya']:
        print("Penghapusan dibatalkan.")
        sys.exit(0)
    
    EarthquakeRecord.query.filter_by(created_by_user_id=user.id).update({'created_by_user_id': None})
    EarthquakeRecord.query.filter_by(approved_by_user_id=user.id).update({'approved_by_user_id': None})
    
    db.session.delete(user)
    db.session.commit()
    
    print(f"Pengguna '{user.full_name}' ({user.username}) berhasil dihapus!")

if __name__ == "__main__":
    app.run(debug=True)
