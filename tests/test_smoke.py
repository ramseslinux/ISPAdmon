def test_customer_import():
    """Verifica que la entidad Customer se puede importar."""
    from api.app.domain.entities.customer import Customer
    assert Customer is not None
    assert Customer.__name__ == "Customer"
