from models import User


def test_user_password_hashing_behaves_correctly():
    user = User(username="unit_test_user")
    user.set_password("SuperSecret123")

    assert user.password_hash != "SuperSecret123"
    assert user.check_password("SuperSecret123") is True
    assert user.check_password("WrongPassword") is False


def test_user_to_dict_excludes_password():
    user = User(username="dict_user", is_admin=True)
    user.set_password("Secret")
    data = user.to_dict()

    assert data["username"] == "dict_user"
    assert data["is_admin"] is True
    assert "password_hash" not in data